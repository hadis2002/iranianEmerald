"""Compare restored rows only between the two explicitly named QA databases."""

import asyncio
import json

from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import create_async_engine

from app.config import settings
from app.database import engine


async def snapshot(name):
    connection_engine = create_async_engine(engine.url.set(database=name))
    try:
        async with connection_engine.connect() as connection:

            def read(conn):
                return {
                    table: conn.execute(
                        text(f'SELECT COUNT(*) FROM "{table}"')
                    ).scalar()
                    for table in sorted(inspect(conn).get_table_names())
                }

            rows = await connection.run_sync(read)
            head = await connection.scalar(
                text("SELECT version_num FROM alembic_version")
            )
            sentinel = await connection.scalar(
                text(
                    "SELECT value_json FROM site_settings WHERE key='qa_migration_sentinel22'"
                )
            )
        return rows, head, sentinel
    finally:
        await connection_engine.dispose()


async def main():
    if (
        settings.app_env != "test"
        or engine.url.host != "db"
        or engine.url.username != "qa"
    ):
        raise RuntimeError("Only the disposable QA PostgreSQL service is accepted")
    source = await snapshot("qa_migration22")
    restored = await snapshot("qa_restore22")
    assert source == restored
    print(
        json.dumps(
            {
                "tables_compared": len(source[0]),
                "rows_compared": sum(source[0].values()),
                "head": source[1],
                "all_counts_match": True,
                "sentinel_matches": True,
            }
        )
    )


asyncio.run(main())
