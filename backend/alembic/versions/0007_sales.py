"""Additive sales snapshots. Also supports databases initialized via create_all."""
from alembic import op
import sqlalchemy as sa

revision = "0007_sales"
down_revision = "0006_email_lang_source"


def upgrade():
    bind = op.get_bind()
    columns = {
        "wholesale_requests": [sa.Column("channel", sa.String(16), nullable=False, server_default="wholesale")],
        "orders": [sa.Column("trade_json", sa.Text())],
        "payment_transactions": [sa.Column("proof_key", sa.String(64))],
        "proforma_invoices": [
            sa.Column("details_json", sa.Text()),
            sa.Column("order_id", sa.String(36), sa.ForeignKey("orders.id")),
        ],
    }
    for table, additions in columns.items():
        existing = {c["name"] for c in sa.inspect(bind).get_columns(table)}
        for column in additions:
            if column.name not in existing:
                op.add_column(table, column)
                if column.name in {"proof_key", "order_id"}:
                    op.create_index(f"uq_{table}_{column.name}", table, [column.name], unique=True)


def downgrade():
    # Earlier releases ignore the additional columns. Preserve financial history.
    pass
