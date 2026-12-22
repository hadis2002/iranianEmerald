"""Rehearse legacy 0008 -> head -> application rollback -> head on NEW QA DB only."""

import asyncio
import json
import os
import subprocess
import sys
import tarfile

from sqlalchemy import inspect, text

from app.config import settings
from app.database import engine


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


async def snapshot():
    async with engine.connect() as connection:

        def read(conn):
            tables = [
                t for t in inspect(conn).get_table_names() if t != "alembic_version"
            ]
            return {
                table: conn.execute(text(f'SELECT COUNT(*) FROM "{table}"')).scalar()
                for table in tables
            }

        return await connection.run_sync(read)


async def main():
    if (
        settings.app_env != "test"
        or engine.url.host != "db"
        or engine.url.database != "qa_migration22"
    ):
        raise RuntimeError(
            "Only the new isolated migration rehearsal database is allowed"
        )
    if await snapshot():
        raise RuntimeError("Rehearsal database must be empty")
    with tarfile.open("/evidence/baseline22.tar") as archive:
        archive.extractall("/tmp/legacy", filter="data")
    legacy = "/tmp/legacy/backend"
    env = {**os.environ, "PYTHONPATH": legacy}
    run(sys.executable, "-m", "app.bootstrap_empty", cwd=legacy, env=env)
    seed = """import asyncio
from app.database import SessionLocal
from app.models import SiteSetting
from app.seed import seed_if_empty
async def main():
    async with SessionLocal() as db:
        await seed_if_empty(db)
        db.add(SiteSetting(key='qa_migration_sentinel22',value_json='{"purpose":"isolated migration rehearsal"}'))
        await db.commit()
asyncio.run(main())
"""
    run(sys.executable, "-c", seed, cwd=legacy, env=env)
    before = await snapshot()
    run(sys.executable, "-m", "alembic", "upgrade", "head", cwd="/app")
    after = await snapshot()
    assert all(after.get(table) == count for table, count in before.items())
    assert all(
        table in after
        for table in ("negotiation_rooms", "collaboration_jobs", "generated_documents")
    )
    async with engine.connect() as connection:
        assert (
            await connection.scalar(
                text(
                    "SELECT value_json FROM site_settings WHERE key='qa_migration_sentinel22'"
                )
            )
            == '{"purpose":"isolated migration rehearsal"}'
        )
    # These revisions intentionally retain correspondence/financial archives on downgrade.
    run(sys.executable, "-m", "alembic", "downgrade", "0008_commerce", cwd="/app")
    assert await snapshot() == after
    run(sys.executable, "-m", "alembic", "upgrade", "head", cwd="/app")
    assert await snapshot() == after
    async with engine.connect() as connection:
        version = await connection.scalar(
            text("SELECT version_num FROM alembic_version")
        )
    print(
        json.dumps(
            {
                "baseline": "0008_commerce",
                "head": version,
                "legacy_tables_preserved": len(before),
                "tables": len(after),
                "sentinel_preserved": True,
                "non_destructive_rollback_reupgrade": True,
            }
        )
    )
    await engine.dispose()


asyncio.run(main())
