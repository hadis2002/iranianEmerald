"""Consent, immutable human/model revisions and durable processing jobs."""
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.negotiation import uid
from app.models.user import utcnow


class CollaborationConsent(Base):
    __tablename__ = "collaboration_consents"
    room_id: Mapped[str] = mapped_column(ForeignKey("negotiation_rooms.id"), primary_key=True)
    side: Mapped[str] = mapped_column(String(8), primary_key=True)
    author_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    version: Mapped[int] = mapped_column(Integer, default=1)
    data_json: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class CollaborationArtifact(Base):
    __tablename__ = "collaboration_artifacts"
    __table_args__ = (UniqueConstraint("room_id", "kind", "version", name="uq_collab_artifact_version"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    room_id: Mapped[str] = mapped_column(ForeignKey("negotiation_rooms.id"), index=True)
    author_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    author_name: Mapped[str] = mapped_column(String(180), default="")
    source_id: Mapped[str | None] = mapped_column(ForeignKey("collaboration_artifacts.id"))
    kind: Mapped[str] = mapped_column(String(20))
    version: Mapped[int] = mapped_column(Integer)
    language: Mapped[str] = mapped_column(String(16))
    provenance: Mapped[str] = mapped_column(String(32))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class CollaborationAudio(Base):
    __tablename__ = "collaboration_audio"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    room_id: Mapped[str] = mapped_column(ForeignKey("negotiation_rooms.id"), index=True)
    author_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    media: Mapped[str] = mapped_column(String(16))
    content: Mapped[bytes] = mapped_column(LargeBinary, deferred=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class CollaborationJob(Base):
    __tablename__ = "collaboration_jobs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    room_id: Mapped[str] = mapped_column(ForeignKey("negotiation_rooms.id"), index=True)
    author_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    source_id: Mapped[str | None] = mapped_column(ForeignKey("collaboration_artifacts.id"))
    audio_id: Mapped[str | None] = mapped_column(ForeignKey("collaboration_audio.id"))
    result_id: Mapped[str | None] = mapped_column(ForeignKey("collaboration_artifacts.id"))
    kind: Mapped[str] = mapped_column(String(20))
    language: Mapped[str] = mapped_column(String(16))
    consent_json: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(20), default="queued", index=True)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    lease: Mapped[str | None] = mapped_column(String(36))
    lease_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_code: Mapped[str | None] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
