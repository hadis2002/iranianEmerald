import uuid
from datetime import datetime, timezone

UTC = timezone.utc
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from sqlalchemy import Index
from app.database import Base
from app.models.user import utcnow


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (Index("ix_sales_status_created","status","created_at","id"), Index("ix_sales_user_created","user_id","created_at","id"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    order_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    tracking_token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    channel: Mapped[str] = mapped_column(String(32), default="retail", index=True)
    status: Mapped[str] = mapped_column(String(32), default="pending_confirmation", index=True)
    guest_email: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    customer_json: Mapped[str] = mapped_column(Text, default="{}")
    address_json: Mapped[str] = mapped_column(Text, default="{}")
    subtotal: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    shipping_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    discount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    currency: Mapped[str] = mapped_column(String(8), default="IRR")
    trade_json: Mapped[str | None] = mapped_column(Text)
    shipping_method_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("shipping_methods.id"), nullable=True)
    tracking_number: Mapped[str | None] = mapped_column(String(80), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    quote_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    idempotency_key: Mapped[str | None] = mapped_column(String(80), unique=True, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    items: Mapped[list["OrderItem"]] = relationship(back_populates="order", cascade="all, delete-orphan")
    payments: Mapped[list["PaymentTransaction"]] = relationship(back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    order_id: Mapped[str] = mapped_column(String(36), ForeignKey("orders.id"), index=True)
    product_id: Mapped[str] = mapped_column(String(36), ForeignKey("products.id"))
    packaging_id: Mapped[str] = mapped_column(String(36), ForeignKey("packaging.id"))
    weight_g: Mapped[int] = mapped_column(Integer)
    quantity: Mapped[int] = mapped_column(Integer)
    unit_price_per_kg: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    packaging_extra: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    line_total: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    product_snapshot_json: Mapped[str] = mapped_column(Text, default="{}")

    order: Mapped[Order] = relationship(back_populates="items")


class PaymentTransaction(Base):
    __tablename__ = "payment_transactions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    order_id: Mapped[str] = mapped_column(String(36), ForeignKey("orders.id"), index=True)
    provider: Mapped[str] = mapped_column(String(32), default="zibal")
    track_id: Mapped[str | None] = mapped_column(String(64), nullable=True, unique=True, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    currency: Mapped[str] = mapped_column(String(8), default="IRR")
    status: Mapped[str] = mapped_column(String(32), default="pending", index=True)
    ref_number: Mapped[str | None] = mapped_column(String(80), nullable=True)
    proof_key: Mapped[str | None] = mapped_column(String(64), unique=True)
    raw_request: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_callback: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_verify: Mapped[str | None] = mapped_column(Text, nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    receipt_path: Mapped[str | None] = mapped_column(String(255), nullable=True)
    receipt_name: Mapped[str | None] = mapped_column(String(180), nullable=True)
    reviewer_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    review_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    order: Mapped[Order] = relationship(back_populates="payments")
