import ast
import string
from pathlib import Path

import pytest
from sqlalchemy import select
from starlette.requests import Request

from app.database import SessionLocal
from app.models import User, UserPreference
from app.notifications.language import (
    _geolocation_url,
    client_ip,
    country_for_request,
    language_for_country,
    refresh_automatic_language_for_request,
    resolve_auth_language,
    resolve_user_language,
)
from app.notifications.registry import EVENTS, render_event_email
from tests.conftest import auth_header


def request_for(peer: str, headers: list[tuple[bytes, bytes]] | None = None) -> Request:
    return Request({"type": "http", "method": "GET", "path": "/", "headers": headers or [], "client": (peer, 1234)})


def test_country_language_rules_and_private_ip_fallback():
    assert language_for_country("IR") == "fa"
    assert language_for_country("DE") == "en"
    assert language_for_country(None) == "en"
    assert client_ip(request_for("127.0.0.1")) == "127.0.0.1"
    assert client_ip(request_for("::1")) == "::1"


def test_proxy_chain_uses_first_untrusted_hop_from_the_right(monkeypatch):
    monkeypatch.setattr("app.notifications.language.settings.trusted_proxy_cidrs", "127.0.0.1/32,10.0.0.0/8")
    request = request_for("127.0.0.1", [(b"x-forwarded-for", b"1.2.3.4, 198.51.100.8, 10.1.1.2")])
    assert client_ip(request) == "198.51.100.8"
    assert client_ip(request_for("203.0.113.4", [(b"x-forwarded-for", b"8.8.8.8")])) == "203.0.113.4"


def test_geolocation_endpoint_is_ssrf_restricted(monkeypatch):
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_url", "https://ipwho.is/{ip}?fields=success,country_code")
    assert _geolocation_url("8.8.8.8").startswith("https://ipwho.is/")
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_url", "http://127.0.0.1/{ip}")
    assert _geolocation_url("8.8.8.8") is None


@pytest.mark.anyio
async def test_trusted_country_header_and_spoofed_header(monkeypatch):
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_development_ip_override", "")
    trusted = request_for("127.0.0.1", [(b"cf-ipcountry", b"IR")])
    assert await country_for_request(trusted) == "IR"
    spoofed = request_for("10.0.0.8", [(b"cf-ipcountry", b"IR"), (b"x-forwarded-for", b"8.8.8.8")])
    assert await country_for_request(spoofed) is None


@pytest.mark.anyio
async def test_development_override_is_used_only_outside_production(monkeypatch):
    monkeypatch.setattr("app.notifications.language.settings.app_env", "development")
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_allow_development_override", True)
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_development_ip_override", "85.185.58.179")
    monkeypatch.setattr("app.notifications.language.lookup_country", lambda ip: "IR" if ip == "85.185.58.179" else None)
    assert await country_for_request(request_for("172.20.0.1")) == "IR"
    monkeypatch.setattr("app.notifications.language.settings.app_env", "production")
    assert await country_for_request(request_for("172.20.0.1")) is None


@pytest.mark.anyio
async def test_development_override_is_disabled_without_explicit_test_gate(monkeypatch):
    monkeypatch.setattr("app.notifications.language.settings.app_env", "development")
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_allow_development_override", False)
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_development_ip_override", "85.185.58.179")
    assert await country_for_request(request_for("172.20.0.1")) is None


@pytest.mark.anyio
async def test_browser_reported_ip_requires_the_explicit_override_gate(monkeypatch):
    monkeypatch.setattr("app.notifications.language.settings.app_env", "development")
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_development_ip_override", "")
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_dev_client_ip_header_enabled", True)
    monkeypatch.setattr("app.notifications.language.lookup_country", lambda ip: "IR" if ip == "85.185.58.179" else None)
    headers = [(b"x-client-public-ip", b"85.185.58.179")]
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_allow_development_override", False)
    assert await country_for_request(request_for("172.20.0.1", headers)) is None
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_allow_development_override", True)
    assert await country_for_request(request_for("172.20.0.1", headers)) == "IR"


@pytest.mark.anyio
async def test_configured_development_ip_wins_over_a_browser_reported_value(monkeypatch):
    monkeypatch.setattr("app.notifications.language.settings.app_env", "test")
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_allow_development_override", True)
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_development_ip_override", "85.185.58.179")
    used: list[str] = []
    def fake_lookup(ip: str) -> str | None:
        used.append(ip)
        return "IR" if ip == "85.185.58.179" else "US"
    monkeypatch.setattr("app.notifications.language.lookup_country", fake_lookup)
    headers = [(b"x-client-public-ip", b"8.8.8.8")]
    assert await country_for_request(request_for("172.20.0.1", headers)) == "IR"
    assert used == ["85.185.58.179"]


@pytest.mark.anyio
async def test_local_ir_lookup_selects_farsi_without_external_request(monkeypatch):
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_provider", "local")
    monkeypatch.setattr("app.notifications.language.settings.ip_geolocation_external_fallback_enabled", False)
    monkeypatch.setattr("app.notifications.language.lookup_country", lambda ip: "IR" if ip == "85.185.58.179" else "US")
    async def forbidden(*_args, **_kwargs): raise AssertionError("external lookup used")
    monkeypatch.setattr("app.notifications.language.httpx.AsyncClient.get", forbidden)
    request = request_for("85.185.58.179")
    assert await country_for_request(request) == "IR"


@pytest.mark.anyio
async def test_manual_language_wins_over_successful_ir_lookup(monkeypatch, client):
    async def no_country(_request): return None
    monkeypatch.setattr("app.notifications.language.country_for_request", no_country)
    async with SessionLocal() as db:
        user = await db.scalar(select(User).where(User.email == "customer@damghan.com"))
        pref = await db.scalar(select(UserPreference).where(UserPreference.user_id == user.id))
        if not pref:
            pref = UserPreference(user_id=user.id)
            db.add(pref)
        pref.email_language, pref.email_language_source = "en", "manual"
        await db.commit()
        language, source, _ = await resolve_auth_language(db, user.email, request_for("85.185.58.179"))
        assert (language, source) == ("en", "manual")


def test_every_registered_event_has_complete_fa_and_en_templates():
    assert EVENTS
    for event, translations in EVENTS.items():
        assert set(translations) == {"fa", "en"}, event
        for language in ("fa", "en"):
            assert {"subject", "title", "body"} <= set(translations[language]), (event, language)
        def fields(value):
            return {name for _, name, _, _ in string.Formatter().parse(value) if name}
        assert fields(translations["fa"]["body"]) == fields(translations["en"]["body"]), event
    subject, text, html = render_event_email("OrderCreated", "fa", {"order": "IR-100"})
    assert "IR-100" in text and "IR-100" in html
    assert 'lang="fa" dir="rtl"' in html
    assert "سفارش" in subject


def test_every_emitted_event_is_registered_and_uses_shared_layout():
    app_root = Path(__file__).parents[2] / "app"
    emitted: set[str] = set()
    for path in app_root.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and getattr(node.func, "id", None) == "emit" and len(node.args) >= 2:
                value = node.args[1]
                if isinstance(value, ast.Constant) and isinstance(value.value, str):
                    emitted.add(value.value)
                elif isinstance(value, ast.IfExp):
                    emitted.update(part.value for part in (value.body, value.orelse) if isinstance(part, ast.Constant) and isinstance(part.value, str))
            if (isinstance(node, ast.Assign)
                    and any(isinstance(target, ast.Name) and target.id == "event" for target in node.targets)
                    and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str)):
                emitted.add(node.value.value)
    assert emitted <= set(EVENTS), sorted(emitted - set(EVENTS))
    for event in emitted:
        for language, direction in (("fa", "rtl"), ("en", "ltr")):
            subject, text, html = render_event_email(event, language, {})
            assert subject and text and "<!doctype html>" in html.lower()
            assert f'lang="{language}" dir="{direction}"' in html


@pytest.mark.anyio
async def test_manual_email_language_is_independent_and_protected(client):
    headers = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    current = await client.get("/api/v1/account/email-preferences", headers=headers)
    assert current.status_code == 200 and current.json()["eligible"] is True
    saved = await client.put("/api/v1/account/email-preferences", headers=headers, json={"email_language": "en"})
    assert saved.status_code == 200
    assert saved.json()["email_language_source"] == "manual"
    invalid = await client.put("/api/v1/account/email-preferences", headers=headers, json={"email_language": "de"})
    assert invalid.status_code == 422

    automatic = await client.put("/api/v1/account/email-preferences", headers=headers, json={"email_language": "auto"})
    assert automatic.status_code == 200
    assert automatic.json()["email_language"] == "auto"
    assert automatic.json()["email_language_source"] != "manual"

    async with SessionLocal() as db:
        user = await db.scalar(select(User).where(User.email == "customer@damghan.com"))
        pref = await db.scalar(select(UserPreference).where(UserPreference.user_id == user.id))
        assert pref.email_language_source != "manual"


@pytest.mark.anyio
async def test_default_english_is_not_treated_as_manual(monkeypatch):
    async def iran(_request): return "IR"
    monkeypatch.setattr("app.notifications.language.country_for_request", iran)
    async with SessionLocal() as db:
        user = await db.scalar(select(User).where(User.email == "customer@damghan.com"))
        pref = await db.scalar(select(UserPreference).where(UserPreference.user_id == user.id))
        if not pref:
            pref = UserPreference(user_id=user.id)
            db.add(pref)
        pref.email_language, pref.email_language_source = "en", "default"
        await db.commit()
        language, source, country = await resolve_auth_language(db, user.email, request_for("127.0.0.1"))
        assert (language, source, country) == ("fa", "automatic", "IR")


@pytest.mark.anyio
async def test_automatic_language_tracks_each_successful_country_change(monkeypatch):
    countries = iter(["IR", "US", "IR", "DE", None])
    async def changing_country(_request): return next(countries)
    monkeypatch.setattr("app.notifications.language.country_for_request", changing_country)
    async with SessionLocal() as db:
        user = await db.scalar(select(User).where(User.email == "customer@damghan.com"))
        pref = await db.scalar(select(UserPreference).where(UserPreference.user_id == user.id))
        if not pref:
            pref = UserPreference(user_id=user.id)
            db.add(pref)
        pref.email_language, pref.email_language_source, pref.detected_country_code = "en", "default", None
        await db.commit()
        observed = []
        for _ in range(5):
            await refresh_automatic_language_for_request(db, user, request_for("127.0.0.1"))
            await db.refresh(pref)
            observed.append((pref.email_language, pref.detected_country_code))
        assert observed == [("fa", "IR"), ("en", "US"), ("fa", "IR"), ("en", "DE"), ("en", "DE")]


@pytest.mark.anyio
async def test_trusted_iran_header_persists_automatic_language_used_for_email(client):
    headers = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    async with SessionLocal() as db:
        user = await db.scalar(select(User).where(User.email == "customer@damghan.com"))
        pref = await db.scalar(select(UserPreference).where(UserPreference.user_id == user.id))
        if not pref:
            pref = UserPreference(user_id=user.id)
            db.add(pref)
        pref.email_language, pref.email_language_source, pref.detected_country_code = "en", "default", None
        await db.commit()

    # The test client's peer is loopback, which TRUSTED_PROXY_CIDRS allows, so
    # this country header is accepted exactly as a reverse proxy would send it.
    response = await client.get("/api/v1/account/email-preferences", headers={**headers, "cf-ipcountry": "IR"})
    assert response.status_code == 200

    async with SessionLocal() as db:
        user = await db.scalar(select(User).where(User.email == "customer@damghan.com"))
        pref = await db.scalar(select(UserPreference).where(UserPreference.user_id == user.id))
        assert (pref.email_language, pref.email_language_source, pref.detected_country_code) == ("fa", "automatic", "IR")
        # The outbox freezes this value, so the delivered email is Farsi.
        assert await resolve_user_language(db, user) == "fa"


@pytest.mark.anyio
async def test_mobile_only_account_does_not_expose_email_preference(client):
    async with SessionLocal() as db:
        user = User(phone="+989120001122", is_phone_verified=True, role="customer", auth_provider="phone_otp")
        db.add(user)
        await db.commit()
        await db.refresh(user)
        from app.services.auth_service import issue_tokens
        tokens = await issue_tokens(db, user)
        await db.commit()
    headers = {"Authorization": f"Bearer {tokens.access_token}"}
    response = await client.get("/api/v1/account/email-preferences", headers=headers)
    assert response.status_code == 200 and response.json() == {"eligible": False}
