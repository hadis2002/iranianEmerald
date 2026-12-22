"""Create one OTP-only seller fixture for the opted-in Gmail owner's LAN test.

Never grants privileges in the main database and never returns a login token.
Both real identities must still prove mailbox ownership through normal OTP.
"""

import asyncio
import json

from sqlalchemy import select
from sqlalchemy.engine import make_url

from app.config import settings
from app.database import SessionLocal
from app.models import AuditLog, User
from app.utils.helpers import dumps


async def main():
    database = make_url(settings.database_url)
    if settings.app_env != "test" or database.host != "db" or database.database != "qa":
        raise SystemExit("Refusing to provision outside isolated QA")
    owner_email = settings.email_preview_real_recipients.split(",")[0].strip().lower()
    local, separator, domain = owner_email.partition("@")
    if not separator or domain != "gmail.com" or "+" in local:
        raise SystemExit("A single opted-in Gmail owner is required")
    seller_email = local + "+seller@gmail.com"
    async with SessionLocal() as db:
        owner = await db.scalar(select(User).where(User.email == owner_email))
        if not owner or not owner.is_active or not owner.is_email_verified:
            raise SystemExit("The opted-in owner must first verify their mailbox")
        seller = await db.scalar(select(User).where(User.email == seller_email))
        created = seller is None
        if seller and (seller.role != "admin" or seller.password_hash is not None):
            raise SystemExit(
                "Existing identity is not a compatible OTP-only seller fixture"
            )
        if not seller:
            seller = User(
                email=seller_email,
                role="admin",
                auth_provider="email_otp",
                first_name="فروشنده محلی",
                last_name="",
                locale="fa",
                password_hash=None,
                is_email_verified=False,
            )
            db.add(seller)
            await db.flush()
            db.add(
                AuditLog(
                    actor_id=None,
                    action="qa.preview_seller_created",
                    entity_type="user",
                    entity_id=seller.id,
                    after_json=dumps(
                        {
                            "role": "admin",
                            "scope": "isolated-local-preview",
                            "otp_required": True,
                        }
                    ),
                )
            )
            await db.commit()
        print(
            json.dumps(
                {
                    "scope": "isolated QA",
                    "created": created,
                    "seller_role": seller.role,
                    "password_enabled": bool(seller.password_hash),
                    "otp_verification_required": True,
                }
            )
        )


if __name__ == "__main__":
    asyncio.run(main())
