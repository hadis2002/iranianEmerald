"""Initialize a new empty PostgreSQL schema. Never infer a legacy schema version."""
import asyncio
from pathlib import Path

from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.script import ScriptDirectory
from sqlalchemy import inspect, text

from app import models  # noqa: F401
from app.database import Base, engine


def bootstrap(connection):
    if connection.dialect.name != "postgresql":
        raise RuntimeError("Only PostgreSQL is supported")
    connection.execute(text("SELECT pg_advisory_xact_lock(7051007)"))
    inspector = inspect(connection)
    if inspector.get_table_names() or inspector.get_view_names():
        raise RuntimeError("Nonempty schema. Check the existing Alembic revision before upgrading.")
    root = Path(__file__).resolve().parents[1]
    config = Config(str(root / "alembic.ini"))
    config.set_main_option("script_location", str(root / "alembic"))
    scripts = ScriptDirectory.from_config(config)
    if scripts.get_current_head() != "0011_generated_documents":
        raise RuntimeError("Review schema bootstrap against the new migration head")
    Base.metadata.create_all(connection, checkfirst=False)
    MigrationContext.configure(connection).stamp(scripts, "0011_generated_documents")


async def main():
    try:
        async with engine.begin() as connection:
            await connection.run_sync(bootstrap)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
