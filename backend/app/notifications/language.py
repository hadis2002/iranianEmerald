"""Central email-language resolution and privacy-preserving IP country lookup.

The effective email language is resolved here and nowhere else:

1. a manual choice in the account profile,
2. the country of the current, real client IP,
3. the last successfully detected automatic language,
4. the configured default language.

The runtime never contains a fixed country, language, or client IP. The only
request-supplied IP that is honoured (and only outside production) is the
explicit development hint described in ``_development_client_ip``.
"""

from __future__ import annotations

import hashlib
import ipaddress
import logging
from functools import lru_cache
from urllib.parse import urlparse

import httpx
from fastapi import Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import User, UserPreference
from app.notifications.geoip import lookup_country
from app.utils.cache import cache_get, cache_set

log = logging.getLogger(__name__)
SUPPORTED = {"fa", "en"}


@lru_cache(maxsize=8)
def _trusted_networks(value: str) -> tuple[ipaddress._BaseNetwork, ...]:
    networks: list[ipaddress._BaseNetwork] = []
    for item in value.split(","):
        item = item.strip()
        if not item:
            continue
        try:
            networks.append(ipaddress.ip_network(item, strict=False))
        except ValueError:
            log.warning("Ignoring invalid TRUSTED_PROXY_CIDRS entry")
    return tuple(networks)


def _parse_ip(value: str | None) -> ipaddress._BaseAddress | None:
    """Parse one address, tolerating quoting, brackets, and IPv4:port forms."""
    if not value:
        return None
    text = value.strip().strip('"')
    if not text:
        return None
    if text.startswith("["):
        end = text.find("]")
        if end == -1:
            return None
        text = text[1:end]
    elif text.count(":") == 1 and "." in text:
        host, port = text.rsplit(":", 1)
        if port.isdigit():
            text = host
    try:
        parsed = ipaddress.ip_address(text)
    except ValueError:
        return None
    if isinstance(parsed, ipaddress.IPv6Address) and parsed.ipv4_mapped:
        return parsed.ipv4_mapped
    return parsed


def _trusted(address: str) -> bool:
    parsed = _parse_ip(address)
    if parsed is None:
        return False
    return any(parsed in network for network in _trusted_networks(settings.trusted_proxy_cidrs))


def _peer_address(request: Request) -> str | None:
    parsed = _parse_ip(request.client.host if request.client else None)
    return str(parsed) if parsed is not None else None


def client_ip(request: Request) -> str | None:
    """Return the closest untrusted hop, or the socket peer when it is direct.

    Forwarded headers are only consulted when the immediate peer is a
    configured trusted proxy. Walking from right to left ignores values an
    attacker prepends. Malformed entries are skipped rather than aborting the
    whole chain, so one bad value cannot disable detection.
    """
    peer = _peer_address(request)
    if peer is None:
        return None
    if not _trusted(peer):
        return peer

    raw_forwarded = request.headers.get("x-forwarded-for") or request.headers.get("x-real-ip") or ""
    chain: list[str] = []
    for item in raw_forwarded.split(","):
        parsed = _parse_ip(item)
        if parsed is not None:
            chain.append(str(parsed))
    for candidate in reversed(chain):
        if not _trusted(candidate):
            return candidate
    return chain[0] if chain else peer


def _development_client_ip(request: Request) -> str | None:
    """Return an explicit development/test IP, never a production one.

    On a workstation the backend sees ``127.0.0.1`` or a private Docker
    gateway, so the real public address never reaches it. The override is
    therefore double-gated by ``APP_ENV`` and
    ``IP_GEOLOCATION_ALLOW_DEVELOPMENT_OVERRIDE``; an explicitly configured
    test IP wins, otherwise a browser-reported public IP is accepted only when
    the development header switch is enabled. The value only selects a
    display language; it is never used for authentication, rate limiting, or
    authorization, and it is ignored entirely when ``APP_ENV=production``.
    """
    if settings.app_env not in {"development", "test"}:
        return None
    if not settings.ip_geolocation_allow_development_override:
        return None
    configured = _parse_ip(settings.ip_geolocation_development_ip_override)
    if configured is not None and configured.is_global:
        return str(configured)
    if not settings.ip_geolocation_dev_client_ip_header_enabled:
        return None
    value = (request.headers.get("x-client-public-ip") or "").strip()
    if not value or "," in value:
        return None
    parsed = _parse_ip(value)
    if parsed is None or not parsed.is_global:
        return None
    return str(parsed)


def _geolocation_url(ip: str) -> str | None:
    """Allow only the reviewed provider endpoint; prevents config-driven SSRF."""
    try:
        url = settings.ip_geolocation_url.format(ip=ip)
        parsed = urlparse(url)
    except (KeyError, ValueError):
        return None
    if parsed.scheme != "https" or parsed.hostname != "ipwho.is" or parsed.username or parsed.password:
        return None
    if parsed.port not in {None, 443}:
        return None
    return url


async def country_for_request(request: Request) -> str | None:
    dev_ip = _development_client_ip(request)
    if dev_ip:
        return lookup_country(dev_ip)

    peer = _peer_address(request)
    if peer and _trusted(peer) and settings.ip_geolocation_cdn_header_enabled:
        header_country = request.headers.get("cf-ipcountry", "").upper()
        if len(header_country) == 2 and header_country.isalpha() and header_country not in {"XX", "T1"}:
            return header_country
    ip = client_ip(request)
    if not ip or not settings.ip_geolocation_enabled:
        return None
    parsed = _parse_ip(ip)
    if parsed is None or not parsed.is_global:
        return None
    if settings.ip_geolocation_provider == "local":
        local_country = lookup_country(ip)
        if local_country or not settings.ip_geolocation_external_fallback_enabled:
            return local_country
    if not settings.ip_geolocation_external_fallback_enabled and settings.ip_geolocation_provider != "ipwhois":
        return None
    key = "email:country:" + hashlib.sha256(ip.encode()).hexdigest()
    cached = await cache_get(key)
    if cached:
        return None if cached == "-" else cached
    country = None
    cache_ttl = 86400
    url = _geolocation_url(ip)
    if not url:
        log.error("IP geolocation URL is not the reviewed HTTPS ipwho.is endpoint")
        return None
    try:
        async with httpx.AsyncClient(timeout=2.5) as client:
            response = await client.get(url)
            if response.status_code == 429:
                retry_after = response.headers.get("retry-after", "")
                cache_ttl = min(max(int(retry_after), 60), 600) if retry_after.isdigit() else 120
                raise httpx.HTTPStatusError("rate limited", request=response.request, response=response)
            response.raise_for_status()
            data = response.json() if response.status_code < 400 else {}
            value = str(data.get("country_code") or "").upper()
            if data.get("success") is not False and len(value) == 2 and value.isalpha():
                country = value
    except Exception:  # noqa: BLE001 - Preserve the established language fallback when optional lookup fails.
        cache_ttl = min(cache_ttl, 120)
        log.warning("IP country lookup unavailable; email language falls back safely")
    await cache_set(key, country or "-", ttl=cache_ttl)
    return country


def language_for_country(country: str | None) -> str:
    return "fa" if country == "IR" else settings.email_default_language


async def get_preference(db: AsyncSession, user_id: str, *, create: bool = False) -> UserPreference | None:
    row = await db.scalar(select(UserPreference).where(UserPreference.user_id == user_id))
    if not row and create:
        row = UserPreference(user_id=user_id, email_language="en", email_language_source="default")
        db.add(row)
        await db.flush()
    return row


async def resolve_email_language(
    db: AsyncSession,
    user: User | None,
    request: Request | None = None,
) -> tuple[str, str, str | None]:
    """Return ``(language, source, country)`` for one user/event.

    A stored value is authoritative only after a real manual selection or a
    previous successful automatic lookup. The schema default (en/default) is
    only a final fallback, never an implicit manual preference.
    """
    pref = await get_preference(db, user.id) if user else None
    if pref and pref.email_language_source == "manual" and pref.email_language in SUPPORTED:
        return pref.email_language, "manual", pref.detected_country_code
    if request is not None:
        country = await country_for_request(request)
        if country:
            return language_for_country(country), "automatic", country
    if pref and pref.email_language_source == "automatic" and pref.email_language in SUPPORTED:
        return pref.email_language, "automatic", pref.detected_country_code
    if pref and pref.email_language in SUPPORTED:
        return pref.email_language, "default", pref.detected_country_code
    return settings.email_default_language, "default", None


async def resolve_user_language(db: AsyncSession, user: User | None) -> str:
    language, _source, _country = await resolve_email_language(db, user)
    return language


async def resolve_auth_language(db: AsyncSession, email: str, request: Request) -> tuple[str, str, str | None]:
    user = await db.scalar(select(User).where(User.email == email))
    return await resolve_email_language(db, user, request)


def otp_language_choice(
    resolved: tuple[str, str, str | None],
    cached: dict | None,
) -> tuple[str, str, str | None]:
    """Prefer a fresh IP result; keep the cached value only as a fallback.

    A cached value from a previous request must never override a successful
    automatic lookup: changing the network (VPN) has to change the next email.
    """
    language, source, country = resolved
    if source == "default" and isinstance(cached, dict) and cached.get("language") in SUPPORTED:
        cached_source = cached.get("source") if cached.get("source") in {"automatic", "default"} else "default"
        return cached["language"], cached_source, cached.get("country")
    return language, source, country


async def persist_authenticated_language(db: AsyncSession, user: User, language: str, source: str, country: str | None) -> None:
    pref = await get_preference(db, user.id, create=True)
    if pref.email_language_source == "manual":
        return
    pref.email_language = language if language in SUPPORTED else settings.email_default_language
    pref.email_language_source = source if source in {"automatic", "default"} else "default"
    pref.detected_country_code = country


async def refresh_automatic_language_for_request(db: AsyncSession, user: User, request: Request) -> None:
    """Refresh only automatic preferences from the current trusted request IP."""
    pref = await get_preference(db, user.id)
    if pref and pref.email_language_source == "manual":
        return
    country = await country_for_request(request)
    if not country:
        return
    language = language_for_country(country)
    if not pref:
        pref = await get_preference(db, user.id, create=True)
    if pref.email_language != language or pref.email_language_source != "automatic" or pref.detected_country_code != country:
        pref.email_language = language
        pref.email_language_source = "automatic"
        pref.detected_country_code = country
        await db.commit()
