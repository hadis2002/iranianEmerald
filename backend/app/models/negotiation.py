"""Durable private collaboration. Revisions and messages are append-only."""
import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.models.user import utcnow


def uid():
    return str(uuid.uuid4())


class NegotiationRoom(Base):
    __tablename__ = "negotiation_rooms"
    __table_args__ = (UniqueConstraint("kind", "request_id", name="uq_negotiation_request"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    kind: Mapped[str] = mapped_column(String(16))
    request_id: Mapped[str] = mapped_column(String(36))
    buyer_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    revision: Mapped[int] = mapped_column(Integer, default=0)
    current_offer: Mapped[int] = mapped_column(Integer, default=0)
    finalized_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class NegotiationMessage(Base):
    __tablename__ = "negotiation_messages"
    __table_args__ = (
        UniqueConstraint("room_id", "author_id", "client_id", name="uq_negotiation_message_retry"),
        Index("ix_negotiation_message_sequence", "room_id", "sequence", unique=True),
    )
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    room_id: Mapped[str] = mapped_column(ForeignKey("negotiation_rooms.id"))
    author_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    role: Mapped[str] = mapped_column(String(8))
    client_id: Mapped[str] = mapped_column(String(64))
    sequence: Mapped[int] = mapped_column(Integer)
    body: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(16), default="auto")
    meeting_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    file_name: Mapped[str | None] = mapped_column(String(180))
    media: Mapped[str | None] = mapped_column(String(8))
    content: Mapped[bytes | None] = mapped_column(LargeBinary, deferred=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class NegotiationOffer(Base):
    __tablename__ = "negotiation_offers"
    __table_args__ = (UniqueConstraint("room_id", "version", name="uq_negotiation_offer_version"),)
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    room_id: Mapped[str] = mapped_column(ForeignKey("negotiation_rooms.id"))
    version: Mapped[int] = mapped_column(Integer)
    author_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    role: Mapped[str] = mapped_column(String(8))
    data_json: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(16), default="proposed")
    buyer_approved_by: Mapped[str | None] = mapped_column(String(36))
    seller_approved_by: Mapped[str | None] = mapped_column(String(36))
    buyer_approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    seller_approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
