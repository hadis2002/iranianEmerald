from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


class Base(DeclarativeBase):
    pass


connect_args = {"check_same_thread": False} if settings.is_sqlite else {}
engine = create_async_engine(
    settings.database_url,
    echo=False,
    future=True,
    connect_args=connect_args,
    pool_pre_ping=not settings.is_sqlite,
)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


_EXTRA_COLUMNS = {
    "users": {
        "google_sub": "VARCHAR(255)",
        "auth_provider": "VARCHAR(32) DEFAULT 'password'",
    },
    "user_preferences": {
        "email_language": "VARCHAR(8) DEFAULT 'en' NOT NULL",
        "email_language_source": "VARCHAR(16) DEFAULT 'default' NOT NULL",
        "detected_country_code": "VARCHAR(2)",
    },
    "wholesale_requests": {
        "province": "VARCHAR(120)",
        "address_line": "TEXT",
        "order_basis": "VARCHAR(16) DEFAULT 'weight'",
        "admin_notes": "TEXT",
        "converted_order_id": "VARCHAR(36)",
    },
    "export_requests": {
        "province": "VARCHAR(120)",
        "address_line": "TEXT",
        "order_basis": "VARCHAR(16) DEFAULT 'weight'",
        "admin_notes": "TEXT",
        "converted_order_id": "VARCHAR(36)",
    },
    "payment_transactions": {
        "receipt_path": "VARCHAR(255)",
        "receipt_name": "VARCHAR(180)",
        "reviewer_id": "VARCHAR(36)",
        "reviewed_at": "DATETIME",
        "review_note": "TEXT",
    },
}


def _ensure_columns(sync_conn) -> None:
    dialect = sync_conn.dialect.name
    for table, columns in _EXTRA_COLUMNS.items():
        existing: set[str] = set()
        if dialect == "sqlite":
            rows = sync_conn.exec_driver_sql(f"PRAGMA table_info({table})").fetchall()
            existing = {row[1] for row in rows}
        else:
            rows = sync_conn.exec_driver_sql(
                f"SELECT column_name FROM information_schema.columns WHERE table_name = '{table}'"
            ).fetchall()
            existing = {row[0] for row in rows}
        if not existing:
            continue
        for name, ddl in columns.items():
            if name in existing:
                continue
            sync_conn.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}")


async def init_db() -> None:
    from app import models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.run_sync(_ensure_columns)
