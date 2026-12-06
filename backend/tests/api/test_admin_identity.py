from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import AuditLog, OtpChallenge, User
from app.services import auth_service
from app.utils.helpers import sha256
from scripts.provision_admin import provision

from tests.conftest import auth_header


@pytest.mark.anyio
async def test_provisioned_admin_otp_and_google_share_one_account(client):
    email = "secure.admin@example.com"
    provisioned, created, role_changed = await provision(email)
    assert created is True
    assert role_changed is True
    assert provisioned.password_hash is None

    code = "482915"
    async with SessionLocal() as db:
        db.add(
            OtpChallenge(
                destination=email,
                channel="email",
                purpose="sign_in",
                code_hash=sha256(code),
                expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
            )
        )
        await db.commit()
        challenge = await db.scalar(
            select(OtpChallenge).where(OtpChallenge.destination == email).order_by(OtpChallenge.created_at.desc())
        )

    verified = await client.post("/api/v1/auth/otp/verify", json={"challenge_id": challenge.id, "code": code})
    assert verified.status_code == 200
    otp_user = verified.json()["tokens"]["user"]
    assert otp_user["id"] == provisioned.id
    assert otp_user["role"] == "admin"

    async with SessionLocal() as db:
        google_tokens = await auth_service.authenticate_google_user(
            db,
            google_sub="google-secure-admin",
            email=email,
            first_name="Secure",
            last_name="Admin",
            locale="en",
            ip="127.0.0.1",
            user_agent="test-suite",
        )
    assert google_tokens.user.id == provisioned.id
    assert google_tokens.user.role == "admin"

    headers = {"Authorization": f"Bearer {google_tokens.access_token}"}
    dashboard = await client.get("/api/v1/admin/dashboard", headers=headers)
    assert dashboard.status_code == 200

    async with SessionLocal() as db:
        count = await db.scalar(select(func.count(User.id)).where(func.lower(User.email) == email))
        audit = await db.scalar(
            select(AuditLog).where(AuditLog.entity_id == provisioned.id).order_by(AuditLog.created_at.desc())
        )
    assert count == 1
    assert audit is not None


@pytest.mark.anyio
async def test_admin_routes_and_role_changes_reject_unauthorized_users(client):
    anonymous = await client.get("/api/v1/admin/dashboard")
    assert anonymous.status_code == 401

    customer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    forbidden_dashboard = await client.get("/api/v1/admin/dashboard", headers=customer)
    assert forbidden_dashboard.status_code == 403

    async with SessionLocal() as db:
        customer_user = await db.scalar(select(User).where(User.email == "customer@damghan.com"))
    escalation = await client.patch(
        f"/api/v1/admin/users/{customer_user.id}",
        headers=customer,
        json={"role": "admin"},
    )
    assert escalation.status_code == 403
    async with SessionLocal() as db:
        unchanged = await db.scalar(select(User).where(User.id == customer_user.id))
    assert unchanged.role == "customer"
