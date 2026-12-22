"""Verify negative permissions without changing financial rows."""

import asyncio

from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.database import engine


async def main():
    if (
        engine.url.username != "qa_collaboration"
        or engine.url.database != "qa"
        or engine.url.host != "db"
    ):
        raise RuntimeError("Only the restricted disposable QA role is accepted")
    for sql in (
        "UPDATE orders SET total=total WHERE false",
        "SELECT password_hash FROM users LIMIT 0",
        "UPDATE negotiation_offers SET status=status WHERE false",
    ):
        try:
            async with engine.begin() as db:
                await db.execute(text(sql))
        except DBAPIError as exc:
            if (
                getattr(exc.orig, "sqlstate", None) != "42501"
                and "permission denied" not in str(exc).lower()
            ):
                raise
        else:
            raise AssertionError(
                "Restricted worker unexpectedly has a sensitive permission"
            )
    print("Worker denied financial writes, password hashes and commercial approvals")


if __name__ == "__main__":
    asyncio.run(main())
