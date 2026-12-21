"""Add private collaboration tables; preserve data on rollback."""
import sqlalchemy as sa
from alembic import op

revision = '0010_collaboration'
down_revision = '0009_negotiation'

def upgrade():
    existing = set(sa.inspect(op.get_bind()).get_table_names())
    if 'collaboration_consents' not in existing:
        op.create_table('collaboration_consents',
            sa.Column('room_id', sa.String(length=36), sa.ForeignKey('negotiation_rooms.id'), primary_key=True, nullable=False),
            sa.Column('side', sa.String(length=8), primary_key=True, nullable=False),
            sa.Column('author_id', sa.String(length=36), sa.ForeignKey('users.id'), primary_key=False, nullable=False),
            sa.Column('version', sa.Integer(), primary_key=False, nullable=False),
            sa.Column('data_json', sa.Text(), primary_key=False, nullable=False),
            sa.Column('updated_at', sa.DateTime(timezone=True), primary_key=False, nullable=False),
        )
    if 'collaboration_artifacts' not in existing:
        op.create_table('collaboration_artifacts',
            sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
            sa.Column('room_id', sa.String(length=36), sa.ForeignKey('negotiation_rooms.id'), primary_key=False, nullable=False),
            sa.Column('author_id', sa.String(length=36), sa.ForeignKey('users.id'), primary_key=False, nullable=False),
            sa.Column('author_name', sa.String(length=180), primary_key=False, nullable=False),
            sa.Column('source_id', sa.String(length=36), sa.ForeignKey('collaboration_artifacts.id'), primary_key=False, nullable=True),
            sa.Column('kind', sa.String(length=20), primary_key=False, nullable=False),
            sa.Column('version', sa.Integer(), primary_key=False, nullable=False),
            sa.Column('language', sa.String(length=16), primary_key=False, nullable=False),
            sa.Column('provenance', sa.String(length=32), primary_key=False, nullable=False),
            sa.Column('content', sa.Text(), primary_key=False, nullable=False),
            sa.Column('created_at', sa.DateTime(timezone=True), primary_key=False, nullable=False),
            sa.UniqueConstraint('room_id', 'kind', 'version', name='uq_collab_artifact_version'),
        )
        op.create_index('ix_collaboration_artifacts_room_id', 'collaboration_artifacts', ['room_id'], unique=False)
    if 'collaboration_audio' not in existing:
        op.create_table('collaboration_audio',
            sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
            sa.Column('room_id', sa.String(length=36), sa.ForeignKey('negotiation_rooms.id'), primary_key=False, nullable=False),
            sa.Column('author_id', sa.String(length=36), sa.ForeignKey('users.id'), primary_key=False, nullable=False),
            sa.Column('media', sa.String(length=16), primary_key=False, nullable=False),
            sa.Column('content', sa.LargeBinary(), primary_key=False, nullable=False),
            sa.Column('created_at', sa.DateTime(timezone=True), primary_key=False, nullable=False),
        )
        op.create_index('ix_collaboration_audio_room_id', 'collaboration_audio', ['room_id'], unique=False)
    if 'collaboration_jobs' not in existing:
        op.create_table('collaboration_jobs',
            sa.Column('id', sa.String(length=36), primary_key=True, nullable=False),
            sa.Column('room_id', sa.String(length=36), sa.ForeignKey('negotiation_rooms.id'), primary_key=False, nullable=False),
            sa.Column('author_id', sa.String(length=36), sa.ForeignKey('users.id'), primary_key=False, nullable=False),
            sa.Column('source_id', sa.String(length=36), sa.ForeignKey('collaboration_artifacts.id'), primary_key=False, nullable=True),
            sa.Column('audio_id', sa.String(length=36), sa.ForeignKey('collaboration_audio.id'), primary_key=False, nullable=True),
            sa.Column('result_id', sa.String(length=36), sa.ForeignKey('collaboration_artifacts.id'), primary_key=False, nullable=True),
            sa.Column('kind', sa.String(length=20), primary_key=False, nullable=False),
            sa.Column('language', sa.String(length=16), primary_key=False, nullable=False),
            sa.Column('consent_json', sa.Text(), primary_key=False, nullable=False),
            sa.Column('status', sa.String(length=20), primary_key=False, nullable=False),
            sa.Column('attempts', sa.Integer(), primary_key=False, nullable=False),
            sa.Column('lease', sa.String(length=36), primary_key=False, nullable=True),
            sa.Column('lease_until', sa.DateTime(timezone=True), primary_key=False, nullable=True),
            sa.Column('error_code', sa.String(length=32), primary_key=False, nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), primary_key=False, nullable=False),
        )
        op.create_index('ix_collaboration_jobs_room_id', 'collaboration_jobs', ['room_id'], unique=False)
        op.create_index('ix_collaboration_jobs_status', 'collaboration_jobs', ['status'], unique=False)


def downgrade():
    # Never delete correspondence, original transcripts or approvals during application rollback.
    pass
