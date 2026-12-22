"""Idempotently provision an administrator without creating a password.

Usage: python -m scripts.provision_admin --email admin@example.com
"""

import argparse
import asyncio

from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import AuditLog, User, UserRole
from app.utils.helpers import dumps, normalize_email


async def provision(email: str) -> tuple[User, bool, bool]:
    normalized = normalize_email(email)
    async with SessionLocal() as db:
        user = await db.scalar(select(User).where(func.lower(User.email) == normalized))
        created = user is None
        role_changed = False
        if user is None:
            user = User(
                email=normalized,
                role=UserRole.ADMIN.value,
                auth_provider="email_otp",
                is_active=True,
                is_email_verified=False,
                locale="fa",
            )
            db.add(user)
            await db.flush()
            role_changed = True
        else:
            before = user.role
            user.is_active = True
            if user.role != UserRole.ADMIN.value:
                user.role = UserRole.ADMIN.value
                role_changed = True
            if not user.auth_provider:
                user.auth_provider = "email_otp"
            if role_changed:
                db.add(
                    AuditLog(
                        actor_id=None,
                        action="user.role.provisioned",
                        entity_type="user",
                        entity_id=user.id,
                        before_json=dumps({"role": before}),
                        after_json=dumps(
                            {
                                "role": UserRole.ADMIN.value,
                                "source": "management_command",
                            }
                        ),
                    )
                )
        if created:
            db.add(
                AuditLog(
                    actor_id=None,
                    action="user.admin.provisioned",
                    entity_type="user",
                    entity_id=user.id,
                    after_json=dumps(
                        {"role": UserRole.ADMIN.value, "source": "management_command"}
                    ),
                )
            )
        await db.commit()
        await db.refresh(user)
        return user, created, role_changed


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", required=True)
    args = parser.parse_args()
    user, created, role_changed = await provision(args.email)
    print(
        f"admin_id={user.id} email={user.email} created={str(created).lower()} "
        f"role_changed={str(role_changed).lower()} role={user.role}"
    )


if __name__ == "__main__":
    asyncio.run(main())
