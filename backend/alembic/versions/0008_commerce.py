"""Commercial metadata and protected, versioned order documents."""
import sqlalchemy as sa
from alembic import op

revision = "0008_commerce"
down_revision = "0007_sales"


def fk(name, entity, **kw):
    return sa.Column(name, sa.String(36), sa.ForeignKey(entity + ".id"), nullable=False, **kw)


def created():
    return sa.Column("created_at", sa.DateTime(timezone=True), nullable=False)


def data():
    return sa.Column("data_json", sa.Text(), nullable=False)


def upgrade():
    inspector = sa.inspect(op.get_bind())
    existing = set(inspector.get_table_names())
    for name in ("wholesale_requests", "export_requests", "packaging"):
        if "details_json" not in {c["name"] for c in inspector.get_columns(name)}:
            op.add_column(name, sa.Column("details_json", sa.Text()))
    if "business_profiles" not in existing:
        op.create_table("business_profiles", fk("user_id", "users", primary_key=True), data(),
                        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False))
    if "sales_publications" not in existing:
        op.create_table("sales_publications", sa.Column("version", sa.Integer(), primary_key=True),
                        fk("author_id", "users"), data(), created())
    if "order_documents" not in existing:
        op.create_table("order_documents", sa.Column("id", sa.String(36), primary_key=True),
                        fk("order_id", "orders"), fk("author_id", "users"),
                        sa.Column("kind", sa.String(32), nullable=False),
                        sa.Column("version", sa.Integer(), nullable=False),
                        sa.Column("digest", sa.String(64), nullable=False),
                        sa.Column("media", sa.String(8), nullable=False),
                        sa.Column("content", sa.LargeBinary(), nullable=False), created(),
                        sa.UniqueConstraint("order_id", "kind", "version", name="uq_order_document_version"))
        op.create_index("ix_documents_order_created", "order_documents", ["order_id", "created_at"])
    if "refund_records" not in existing:
        op.create_table("refund_records", sa.Column("id", sa.String(36), primary_key=True),
                        fk("order_id", "orders"), fk("actor_id", "users"),
                        sa.Column("proof_key", sa.String(64), nullable=False, unique=True), data(), created())
        op.create_index("ix_refund_records_order_id", "refund_records", ["order_id"])
    for table, index, fields in [
        ("orders", "ix_sales_status_created", ["status","created_at","id"]),
        ("orders", "ix_sales_user_created", ["user_id","created_at","id"]),
        ("audit_logs", "ix_order_history", ["entity_type","entity_id","created_at"]),
    ]:
        if index not in {i["name"] for i in inspector.get_indexes(table)}:
            op.create_index(index, table, fields)


def downgrade():
    # Keep financial and document history for a forward-compatible application rollback.
    pass
