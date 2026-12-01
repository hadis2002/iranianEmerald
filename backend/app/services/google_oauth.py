import json
import logging
import secrets
from typing import Any
from urllib.parse import urlencode

import httpx
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token

from app.config import settings
from app.exceptions import BadRequestError, ServiceUnavailableError, UnauthorizedError
from app.utils.cache import cache_delete, cache_get, cache_set
from app.utils.helpers import dumps

log = logging.getLogger(__name__)

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
SCOPES = "openid email profile"


def _require_google_config() -> None:
    if not settings.google_oauth_configured:
        raise ServiceUnavailableError(
            "Google sign-in is not configured",
            code="google_auth_not_configured",
        )


def _state_key(state: str) -> str:
    return f"oauth:state:{state}"


def _exchange_key(code: str) -> str:
    return f"oauth:exchange:{code}"


async def create_authorization_url(
    locale: str = "fa",
    return_to: str | None = None,
    link_user_id: str | None = None,
) -> str:
    _require_google_config()
    state = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(16)
    payload = dumps(
        {
            "nonce": nonce,
            "locale": locale,
            "return_to": return_to or "",
            "link_user_id": link_user_id or "",
        }
    )
    await cache_set(_state_key(state), payload, ttl=600)
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.resolved_google_redirect_uri,
        "response_type": "code",
        "scope": SCOPES,
        "state": state,
        "nonce": nonce,
        "access_type": "online",
        "prompt": "select_account",
    }
    return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"


async def pop_oauth_state(state: str) -> dict[str, str]:
    if not state:
        raise BadRequestError("OAuth state is missing", code="invalid_oauth_state")
    raw = await cache_get(_state_key(state))
    await cache_delete(_state_key(state))
    if not raw:
        raise BadRequestError("OAuth state is invalid or expired", code="invalid_oauth_state")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise BadRequestError("OAuth state is invalid", code="invalid_oauth_state") from None
    return {k: str(v) for k, v in data.items()}


async def exchange_code_for_profile(code: str, expected_nonce: str) -> dict[str, Any]:
    _require_google_config()
    if not code:
        raise BadRequestError("Authorization code is missing", code="google_auth_failed")
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                GOOGLE_TOKEN_URL,
                data={
                    "code": code,
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "redirect_uri": settings.resolved_google_redirect_uri,
                    "grant_type": "authorization_code",
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
    except httpx.HTTPError:
        log.warning("Google token exchange network failure")
        raise ServiceUnavailableError(
            "Google sign-in is temporarily unavailable",
            code="google_auth_failed",
        ) from None
    if response.status_code != 200:
        log.warning("Google token exchange rejected status=%s", response.status_code)
        raise UnauthorizedError("Google sign-in failed", code="google_auth_failed")
    body = response.json()
    id_tok = body.get("id_token")
    if not id_tok:
        raise UnauthorizedError("Google sign-in failed", code="google_auth_failed")
    try:
        profile = google_id_token.verify_oauth2_token(
            id_tok,
            google_requests.Request(),
            settings.google_client_id,
        )
    except ValueError:
        log.warning("Google ID token validation failed")
        raise UnauthorizedError("Google sign-in failed", code="google_auth_failed") from None
    if profile.get("iss") not in {"accounts.google.com", "https://accounts.google.com"}:
        raise UnauthorizedError("Google sign-in failed", code="google_auth_failed")
    nonce = profile.get("nonce")
    if expected_nonce and nonce != expected_nonce:
        raise BadRequestError("OAuth nonce mismatch", code="invalid_oauth_state")
    if not profile.get("email_verified"):
        raise UnauthorizedError("Google account email is not verified", code="google_auth_failed")
    sub = profile.get("sub")
    email = profile.get("email")
    if not sub or not email:
        raise UnauthorizedError("Google sign-in failed", code="google_auth_failed")
    return profile


async def store_exchange_payload(exchange_code: str, payload: dict[str, str]) -> None:
    await cache_set(_exchange_key(exchange_code), dumps(payload), ttl=120)


async def pop_exchange_payload(exchange_code: str) -> dict[str, str]:
    if not exchange_code:
        raise BadRequestError("Sign-in code is missing", code="google_auth_failed")
    raw = await cache_get(_exchange_key(exchange_code))
    await cache_delete(_exchange_key(exchange_code))
    if not raw:
        raise BadRequestError("Sign-in code is invalid or expired", code="google_auth_failed")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        raise BadRequestError("Sign-in code is invalid", code="google_auth_failed") from None
    return {k: str(v) for k, v in data.items()}
