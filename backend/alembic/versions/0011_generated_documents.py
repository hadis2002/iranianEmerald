"""Add immutable multilingual PDF archives; no existing records are changed."""
import sqlalchemy as sa
from alembic import op

revision = "0011_generated_documents"
down_revision = "0010_collaboration"
branch_labels = None
depends_on = None


def upgrade():
    if "generated_documents" not in sa.inspect(op.get_bind()).get_table_names():
        op.create_table("generated_documents",
            sa.Column("id", sa.String(36), primary_key=True),
            sa.Column("kind", sa.String(24), nullable=False),
            sa.Column("source_id", sa.String(36), nullable=False),
            sa.Column("language", sa.String(2), nullable=False),
            sa.Column("revision", sa.Integer(), nullable=False),
            sa.Column("number", sa.String(80), nullable=False),
            sa.Column("template_version", sa.Integer(), nullable=False),
            sa.Column("snapshot_json", sa.Text(), nullable=False),
            sa.Column("digest", sa.String(64), nullable=False),
            sa.Column("content", sa.LargeBinary(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("kind", "source_id", "language", "revision", name="uq_generated_document"))
        op.create_index("ix_generated_documents_source_id", "generated_documents", ["source_id"])


def downgrade():
    # Keep issued commercial records during application rollback.
    pass
