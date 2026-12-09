"""central email language preferences

Revision ID: 0004_email_language
Revises: 0003_customer_identity
"""

from alembic import op
import sqlalchemy as sa

revision = "0004_email_language"
down_revision = "0003_customer_identity"
branch_labels = None
depends_on = None


def upgrade() -> None:
    existing = {column["name"] for column in sa.inspect(op.get_bind()).get_columns("user_preferences")}
    if "email_language" not in existing:
        op.add_column("user_preferences", sa.Column("email_language", sa.String(8), server_default="en", nullable=False))
    if "email_language_source" not in existing:
        op.add_column("user_preferences", sa.Column("email_language_source", sa.String(16), server_default="default", nullable=False))
    if "detected_country_code" not in existing:
        op.add_column("user_preferences", sa.Column("detected_country_code", sa.String(2), nullable=True))


def downgrade() -> None:
    op.drop_column("user_preferences", "detected_country_code")
    op.drop_column("user_preferences", "email_language_source")
    op.drop_column("user_preferences", "email_language")
