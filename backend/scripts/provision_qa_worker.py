"""Create a restricted worker role in the disposable QA database only."""

import asyncio

from sqlalchemy import text

from app.config import settings
from app.database import engine


async def main():
    url = engine.url
    if settings.app_env != "test" or url.host != "db" or url.database != "qa":
        raise RuntimeError("Only the disposable Compose QA database is accepted")
    async with engine.begin() as db:
        exists = await db.scalar(
            text("SELECT 1 FROM pg_roles WHERE rolname='qa_collaboration'")
        )
        if not exists:
            await db.execute(
                text(
                    "CREATE ROLE qa_collaboration LOGIN PASSWORD 'qa-worker-test-only-21' NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOBYPASSRLS"
                )
            )
        await db.execute(text("GRANT CONNECT ON DATABASE qa TO qa_collaboration"))
        await db.execute(text("GRANT USAGE ON SCHEMA public TO qa_collaboration"))
        for table in (
            "collaboration_artifacts",
            "collaboration_audio",
            "collaboration_consents",
            "collaboration_jobs",
            "negotiation_rooms",
        ):
            await db.execute(text(f"GRANT SELECT ON {table} TO qa_collaboration"))
        await db.execute(
            text(
                "GRANT SELECT (id, first_name, last_name) ON users TO qa_collaboration"
            )
        )
        await db.execute(
            text("GRANT INSERT ON collaboration_artifacts TO qa_collaboration")
        )
        await db.execute(
            text(
                "GRANT UPDATE (status, attempts, lease, lease_until, result_id, error_code) ON collaboration_jobs TO qa_collaboration"
            )
        )
        await db.execute(
            text("GRANT UPDATE (revision) ON negotiation_rooms TO qa_collaboration")
        )
    print("Restricted QA collaboration role provisioned")


if __name__ == "__main__":
    asyncio.run(main())
