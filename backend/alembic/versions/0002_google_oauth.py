"""google oauth user fields

Revision ID: 0002_google_oauth
Revises: 0001_initial
Create Date: 2026-09-18
"""

from alembic import op
import sqlalchemy as sa

revision = "0002_google_oauth"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    dialect = bind.dialect.name
    if dialect == "sqlite":
        rows = bind.exec_driver_sql("PRAGMA table_info(users)").fetchall()
        existing = {row[1] for row in rows}
        if "google_sub" not in existing:
            bind.exec_driver_sql("ALTER TABLE users ADD COLUMN google_sub VARCHAR(255)")
            bind.exec_driver_sql("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_google_sub ON users (google_sub)")
        if "auth_provider" not in existing:
            bind.exec_driver_sql("ALTER TABLE users ADD COLUMN auth_provider VARCHAR(32) DEFAULT 'password'")
        return
    op.add_column("users", sa.Column("google_sub", sa.String(255), nullable=True))
    op.add_column("users", sa.Column("auth_provider", sa.String(32), server_default="password", nullable=False))
    op.create_index("ix_users_google_sub", "users", ["google_sub"], unique=True)


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        return
    op.drop_index("ix_users_google_sub", table_name="users")
    op.drop_column("users", "auth_provider")
    op.drop_column("users", "google_sub")
