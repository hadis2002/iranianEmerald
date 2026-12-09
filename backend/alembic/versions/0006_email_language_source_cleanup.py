"""normalize email language source without changing real manual choices

Revision ID: 0006_email_lang_source
Revises: 0005_email_outbox
"""

from alembic import op

revision = "0006_email_lang_source"
down_revision = "0005_email_outbox"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 0004 created legacy rows as en/default. Preserve manual rows exactly;
    # only repair invalid/null sources so a default never masquerades as manual.
    op.execute(
        "UPDATE user_preferences SET email_language_source = 'default' "
        "WHERE email_language_source IS NULL OR email_language_source NOT IN ('default', 'automatic', 'manual')"
    )


def downgrade() -> None:
    pass
