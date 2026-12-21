"""Add private collaboration tables; preserve data on rollback."""
import sqlalchemy as sa
from alembic import op

revision = '0009_negotiation'
down_revision = '0008_commerce'

def upgrade():
    existing = set(sa.inspect(op.get_bind()).get_table_names())
    if 'negotiation_rooms' not in existing:
        op.create_table('negotiation_rooms',
            sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
            sa.Column('kind', sa.String(length=16), primary_key=False, nullable=False),
            sa.Column('request_id', sa.String(length=36), primary_key=False, nullable=False),
            sa.Column('buyer_id', sa.String(length=36), sa.ForeignKey('users.id'), primary_key=False, nullable=False),
            sa.Column('revision', sa.Integer(), primary_key=False, nullable=False),
            sa.Column('current_offer', sa.Integer(), primary_key=False, nullable=False),
            sa.Column('finalized_at', sa.DateTime(timezone=True), primary_key=False, nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), primary_key=False, nullable=False),
            sa.UniqueConstraint('kind', 'request_id', name='uq_negotiation_request'),
        )
    if 'negotiation_messages' not in existing:
        op.create_table('negotiation_messages',
            sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
            sa.Column('room_id', sa.String(length=36), sa.ForeignKey('negotiation_rooms.id'), primary_key=False, nullable=False),
            sa.Column('author_id', sa.String(length=36), sa.ForeignKey('users.id'), primary_key=False, nullable=False),
            sa.Column('role', sa.String(length=8), primary_key=False, nullable=False),
            sa.Column('client_id', sa.String(length=64), primary_key=False, nullable=False),
            sa.Column('sequence', sa.Integer(), primary_key=False, nullable=False),
            sa.Column('body', sa.Text(), primary_key=False, nullable=False),
            sa.Column('language', sa.String(length=16), primary_key=False, nullable=False),
            sa.Column('meeting_at', sa.DateTime(timezone=True), primary_key=False, nullable=True),
            sa.Column('file_name', sa.String(length=180), primary_key=False, nullable=True),
            sa.Column('media', sa.String(length=8), primary_key=False, nullable=True),
            sa.Column('content', sa.LargeBinary(), primary_key=False, nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), primary_key=False, nullable=False),
            sa.UniqueConstraint('room_id', 'author_id', 'client_id', name='uq_negotiation_message_retry'),
        )
        op.create_index('ix_negotiation_message_sequence', 'negotiation_messages', ['room_id', 'sequence'], unique=True)
    if 'negotiation_offers' not in existing:
        op.create_table('negotiation_offers',
            sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
            sa.Column('room_id', sa.String(length=36), sa.ForeignKey('negotiation_rooms.id'), primary_key=False, nullable=False),
            sa.Column('version', sa.Integer(), primary_key=False, nullable=False),
            sa.Column('author_id', sa.String(length=36), sa.ForeignKey('users.id'), primary_key=False, nullable=False),
            sa.Column('role', sa.String(length=8), primary_key=False, nullable=False),
            sa.Column('data_json', sa.Text(), primary_key=False, nullable=False),
            sa.Column('status', sa.String(length=16), primary_key=False, nullable=False),
            sa.Column('buyer_approved_by', sa.String(length=36), primary_key=False, nullable=True),
            sa.Column('seller_approved_by', sa.String(length=36), primary_key=False, nullable=True),
            sa.Column('buyer_approved_at', sa.DateTime(timezone=True), primary_key=False, nullable=True),
            sa.Column('seller_approved_at', sa.DateTime(timezone=True), primary_key=False, nullable=True),
            sa.Column('expires_at', sa.DateTime(timezone=True), primary_key=False, nullable=False),
            sa.Column('created_at', sa.DateTime(timezone=True), primary_key=False, nullable=False),
            sa.UniqueConstraint('room_id', 'version', name='uq_negotiation_offer_version'),
        )


def downgrade():
    # Never delete correspondence, original transcripts or approvals during application rollback.
    pass
