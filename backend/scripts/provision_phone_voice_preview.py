"""Two explicitly requested phone-only QA fixtures; normal OTP is still required."""
import asyncio
import json

from sqlalchemy import select
from sqlalchemy.engine import make_url

from app.config import settings
from app.database import SessionLocal
from app.models import AuditLog, User, WholesaleRequest
from app.schemas.common import WholesaleRequestIn
from app.services.b2b_service import create_wholesale_request
from app.services.negotiation import room_for
from app.utils.helpers import dumps


async def main():
    database = make_url(settings.database_url)
    if settings.app_env != "test" or database.host != "db" or database.database != "qa":
        raise SystemExit("Refusing to create fixtures outside isolated QA")
    async with SessionLocal() as db:
        users = {}
        for phone, role, name in [("09120000001", "admin", "فروشنده تست صوت"), ("09120000002", "customer", "خریدار تست صوت")]:
            user = await db.scalar(select(User).where(User.phone == phone))
            if user and (user.role != role or user.email or user.password_hash or user.auth_provider != "phone_otp"):
                raise SystemExit("Existing identity is not a compatible local phone fixture")
            if not user:
                user = User(phone=phone, role=role, first_name=name, last_name="", locale="fa", auth_provider="phone_otp", password_hash=None, is_phone_verified=False)
                db.add(user)
                await db.flush()
                db.add(AuditLog(actor_id=None, action="qa.phone_voice_fixture", entity_type="user", entity_id=user.id, after_json=dumps({"role": role, "scope": "isolated-local-preview", "otp_required": True})))
            users[role] = user
        await db.commit()
        marker = "QA-LOCAL-PHONE-VOICE-PREVIEW-22"
        item = await db.scalar(select(WholesaleRequest).where(WholesaleRequest.user_id == users["customer"].id, WholesaleRequest.notes == marker).order_by(WholesaleRequest.created_at.desc()).limit(1))
        if not item:
            item = await create_wholesale_request(db, WholesaleRequestIn(name="QA local voice", email="voice-qa@example.com", phone="09120000002", country="IR", city="QA", packaging_code="bulk", weight_g=5000, quantity=1, notes=marker), users["customer"].id)
        _, room = await room_for(db, "wholesale", item.id, users["customer"])
        await db.commit()
        print(json.dumps({"scope": "isolated QA only", "seller_phone": "09120000001", "buyer_phone": "09120000002", "otp_required": True, "external_sms": False, "request_path": "/negotiations/wholesale/" + item.id, "room_id": room.id}))


if __name__ == "__main__":
    asyncio.run(main())
