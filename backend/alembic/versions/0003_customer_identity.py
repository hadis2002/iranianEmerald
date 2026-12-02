"""customer identity, preferences, otp, and address metadata

Revision ID: 0003_customer_identity
Revises: 0002_google_oauth
Create Date: 2026-12-02
"""

from alembic import op
import sqlalchemy as sa

revision = "0003_customer_identity"
down_revision = "0002_google_oauth"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column("users", "email", existing_type=sa.String(255), nullable=True)
    op.add_column("users", sa.Column("is_phone_verified", sa.Boolean(), server_default=sa.false(), nullable=False))
    op.add_column("users", sa.Column("avatar_url", sa.String(500), nullable=True))
    op.add_column("users", sa.Column("birth_date", sa.Date(), nullable=True))
    op.add_column("users", sa.Column("country", sa.String(2), nullable=True))
    op.create_unique_constraint("uq_users_phone", "users", ["phone"])

    op.add_column("addresses", sa.Column("label", sa.String(80), server_default="Home", nullable=False))
    op.add_column("addresses", sa.Column("delivery_instructions", sa.Text(), nullable=True))
    op.add_column("addresses", sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True))

    op.create_table(
        "user_preferences",
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), primary_key=True),
        sa.Column("interface_locale", sa.String(8), server_default="fa", nullable=False),
        sa.Column("message_locale", sa.String(8), server_default="fa", nullable=False),
        sa.Column("email_transactional", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("in_app_transactional", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("marketing_email", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("newsletter", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("product_recommendations", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("cart_reminders", sa.Boolean(), server_default=sa.false(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_table(
        "otp_challenges",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("destination", sa.String(255), nullable=False),
        sa.Column("channel", sa.String(16), nullable=False),
        sa.Column("purpose", sa.String(32), server_default="sign_in", nullable=False),
        sa.Column("code_hash", sa.String(64), nullable=False),
        sa.Column("attempts", sa.Integer(), server_default="0", nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("consumed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("ip_address", sa.String(64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("id", "destination", name="uq_otp_challenge_destination"),
    )
    op.create_index("ix_otp_challenges_destination", "otp_challenges", ["destination"])
    op.create_index("ix_otp_challenges_purpose", "otp_challenges", ["purpose"])
    op.create_index("ix_otp_challenges_expires_at", "otp_challenges", ["expires_at"])


def downgrade() -> None:
    op.drop_table("otp_challenges")
    op.drop_table("user_preferences")
    op.drop_column("addresses", "updated_at")
    op.drop_column("addresses", "delivery_instructions")
    op.drop_column("addresses", "label")
    op.drop_constraint("uq_users_phone", "users", type_="unique")
    op.drop_column("users", "country")
    op.drop_column("users", "birth_date")
    op.drop_column("users", "avatar_url")
    op.drop_column("users", "is_phone_verified")
    op.alter_column("users", "email", existing_type=sa.String(255), nullable=False)
