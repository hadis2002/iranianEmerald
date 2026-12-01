import jwt
from datetime import datetime, timedelta, timezone

UTC = timezone.utc

from app.config import settings
from tests.conftest import auth_header


async def test_expired_access_token(client):
    payload = {
        "sub": "missing",
        "role": "customer",
        "type": "access",
        "jti": "x",
        "exp": int((datetime.now(UTC) - timedelta(minutes=1)).timestamp()),
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    response = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


async def test_refresh_token_as_access_rejected(client):
    login = await client.post("/api/v1/auth/login", json={"email": "customer@damghan.com", "password": "CustomerPass123!"})
    refresh = login.json()["refresh_token"]
    response = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {refresh}"})
    assert response.status_code == 401


async def test_export_packaging_rejected_on_retail(client):
    response = await client.post(
        "/api/v1/pricing/quote",
        json={"items": [{"product_slug": "damghan-baklava", "packaging_code": "export", "weight_g": 5000, "quantity": 1}], "channel": "retail"},
    )
    assert response.status_code == 400


async def test_admin_can_list_orders(client):
    headers = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    response = await client.get("/api/v1/admin/orders", headers=headers)
    assert response.status_code == 200
