from urllib.parse import parse_qs, urlparse

import pytest
from sqlalchemy import select

from app.config import get_settings
from app.database import SessionLocal
from app.models import User
from app.services import auth_service, google_oauth
from app.utils.cache import cache_set
from app.utils.helpers import dumps
from tests.conftest import auth_header


@pytest.fixture(autouse=True)
def google_env(monkeypatch):
    monkeypatch.setenv("GOOGLE_CLIENT_ID", "test-google-client-id")
    monkeypatch.setenv("GOOGLE_CLIENT_SECRET", "test-google-client-secret")
    get_settings.cache_clear()


async def test_register_and_forgot_password_work(client):
    email = "dual.auth@example.com"
    register = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Secret12345", "first_name": "A", "last_name": "B", "locale": "en"},
    )
    assert register.status_code == 200, register.text
    forgot = await client.post("/api/v1/auth/forgot-password", json={"email": email})
    assert forgot.status_code == 200
    assert forgot.json().get("reset_token")


async def test_google_new_user_and_repeat_login(client):
    async with SessionLocal() as db:
        first = await auth_service.authenticate_google_user(
            db,
            google_sub="google-sub-100",
            email="google.new@example.com",
            first_name="G",
            last_name="User",
            locale="en",
            ip="127.0.0.1",
            user_agent="pytest",
        )
        second = await auth_service.authenticate_google_user(
            db,
            google_sub="google-sub-100",
            email="google.new@example.com",
            first_name="G",
            last_name="User",
            locale="en",
            ip="127.0.0.1",
            user_agent="pytest",
        )
    assert first.user.email == "google.new@example.com"
    assert second.user.id == first.user.id


async def test_google_does_not_hijack_password_account(client):
    from app.exceptions import ConflictError

    async with SessionLocal() as db:
        with pytest.raises(ConflictError) as exc:
            await auth_service.authenticate_google_user(
                db,
                google_sub="google-sub-customer",
                email="customer@damghan.com",
                first_name="Leila",
                last_name="Karimi",
                locale="fa",
                ip=None,
                user_agent=None,
            )
    assert exc.value.code == "google_link_required"


async def test_link_google_to_password_account(client):
    async with SessionLocal() as db:
        user = await db.scalar(select(User).where(User.email == "customer@damghan.com"))
        assert user
        tokens = await auth_service.link_google_to_user(
            db,
            user,
            google_sub="google-sub-customer",
            email="customer@damghan.com",
            ip=None,
            user_agent=None,
        )
    assert tokens.user.auth_provider == "linked"
    assert tokens.user.has_google


async def test_google_only_user_can_set_password(client):
    async with SessionLocal() as db:
        created = await auth_service.authenticate_google_user(
            db,
            google_sub="google-sub-setpw",
            email="google.setpw@example.com",
            first_name="G",
            last_name="O",
            locale="en",
            ip=None,
            user_agent=None,
        )
        user = await db.scalar(select(User).where(User.id == created.user.id))
        await auth_service.change_password(db, user, None, "Newpass123")
        await db.refresh(user)
        assert user.password_hash
        assert user.auth_provider == "linked"


async def test_google_oauth_callback_invalid_state(client):
    response = await client.get("/api/v1/auth/google/callback", params={"code": "abc", "state": "missing"}, follow_redirects=False)
    assert response.status_code == 302
    assert "error=invalid_oauth_state" in response.headers["location"]


async def test_google_exchange_and_protected_route(client, monkeypatch):
    profile = {
        "sub": "google-sub-exchange",
        "email": "exchange.user@example.com",
        "email_verified": True,
        "given_name": "Ex",
        "family_name": "Change",
        "iss": "accounts.google.com",
        "nonce": "nonce-1",
    }

    async def fake_exchange(code: str, nonce: str):
        return profile

    monkeypatch.setattr(google_oauth, "exchange_code_for_profile", fake_exchange)
    state = "state-token-xyz"
    await cache_set(google_oauth._state_key(state), dumps({"nonce": "nonce-1", "locale": "en", "return_to": "", "link_user_id": ""}), ttl=600)

    callback = await client.get(
        "/api/v1/auth/google/callback",
        params={"code": "auth-code", "state": state},
        follow_redirects=False,
    )
    query = parse_qs(urlparse(callback.headers["location"]).query)
    exchange_code = query["code"][0]

    exchanged = await client.post("/api/v1/auth/google/exchange", json={"code": exchange_code})
    assert exchanged.status_code == 200
    access = exchanged.json()["access_token"]
    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access}"})
    assert me.status_code == 200
    assert me.json()["email"] == "exchange.user@example.com"


async def test_password_login_still_works_for_seeded_users(client):
    headers = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    me = await client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200


async def test_invalid_google_exchange_rejected(client):
    response = await client.post("/api/v1/auth/google/exchange", json={"code": "not-a-real-code"})
    assert response.status_code == 400


async def test_google_only_set_password_via_api(client):
    import uuid

    email = f"google.api.{uuid.uuid4().hex[:8]}@example.com"
    async with SessionLocal() as db:
        tokens = await auth_service.authenticate_google_user(
            db,
            google_sub=f"sub-{uuid.uuid4().hex}",
            email=email,
            first_name="G",
            last_name="O",
            locale="en",
            ip=None,
            user_agent=None,
        )
    access = tokens.access_token
    headers = {"Authorization": f"Bearer {access}"}
    weak = await client.post("/api/v1/auth/change-password", headers=headers, json={"new_password": "abcdefgh"})
    assert weak.status_code == 422
    assert weak.json()["code"] == "validation_error"
    ok = await client.post("/api/v1/auth/change-password", headers=headers, json={"new_password": "Newpass123"})
    assert ok.status_code == 200
    me = await client.get("/api/v1/auth/me", headers=headers)
    assert me.json()["has_password"] is True
    assert me.json()["has_google"] is True
    login = await client.post("/api/v1/auth/login", json={"email": email, "password": "Newpass123"})
    assert login.status_code == 200
