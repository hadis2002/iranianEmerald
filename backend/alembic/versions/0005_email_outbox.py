"""durable transactional email outbox

Revision ID: 0005_email_outbox
Revises: 0004_email_language
"""
from alembic import op
import sqlalchemy as sa

revision = "0005_email_outbox"
down_revision = "0004_email_language"
branch_labels = None
depends_on = None


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if "email_outbox" in inspector.get_table_names():
        return
    op.create_table(
        "email_outbox",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("event_type", sa.String(80), nullable=False),
        sa.Column("recipient", sa.String(255), nullable=False),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("language", sa.String(8), nullable=False, server_default="en"),
        sa.Column("template_key", sa.String(80), nullable=False),
        sa.Column("payload_json", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("status", sa.String(16), nullable=False, server_default="pending"),
        sa.Column("priority", sa.Integer(), nullable=False, server_default="100"),
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_attempts", sa.Integer(), nullable=False, server_default="6"),
        sa.Column("next_attempt_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_attempt_at", sa.DateTime(timezone=True)),
        sa.Column("last_error", sa.String(500)),
        sa.Column("idempotency_key", sa.String(128), nullable=False),
        sa.Column("provider_message_id", sa.String(255)),
        sa.Column("locked_by", sa.String(80)),
        sa.Column("lock_token", sa.String(64)),
        sa.Column("locked_until", sa.DateTime(timezone=True)),
        sa.Column("expires_at", sa.DateTime(timezone=True)),
        sa.Column("sent_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("idempotency_key", name="uq_email_outbox_idempotency_key"),
    )
    op.create_index("ix_email_outbox_claim", "email_outbox", ["status", "next_attempt_at", "priority"])
    op.create_index("ix_email_outbox_recipient_created", "email_outbox", ["recipient", "created_at"])
    for column in ("event_type", "recipient", "user_id", "status", "next_attempt_at", "locked_until", "created_at"):
        op.create_index(f"ix_email_outbox_{column}", "email_outbox", [column])


def downgrade() -> None:
    op.drop_table("email_outbox")
