import uuid
from datetime import datetime, timezone

UTC = timezone.utc
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.user import utcnow


class Product(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    slug: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    sku: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name_json: Mapped[str] = mapped_column(Text)
    description_json: Mapped[str] = mapped_column(Text)
    story_json: Mapped[str] = mapped_column(Text, default="{}")
    ingredients_json: Mapped[str] = mapped_column(Text, default="[]")
    features_json: Mapped[str] = mapped_column(Text, default="[]")
    images_json: Mapped[str] = mapped_column(Text, default="[]")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    prices: Mapped[list["Price"]] = relationship(back_populates="product")


class Packaging(Base):
    __tablename__ = "packaging"
    details_json: Mapped[str | None] = mapped_column(Text)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    title_json: Mapped[str] = mapped_column(Text)
    description_json: Mapped[str] = mapped_column(Text, default="{}")
    material_json: Mapped[str] = mapped_column(Text, default="{}")
    min_weight_g: Mapped[int] = mapped_column(Integer, default=250)
    max_weight_g: Mapped[int] = mapped_column(Integer, default=30000)
    min_qty: Mapped[int] = mapped_column(Integer, default=1)
    max_qty: Mapped[int] = mapped_column(Integer, default=50)
    allowed_channels_json: Mapped[str] = mapped_column(Text, default='["retail"]')
    extra_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0"))
    image: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)


class Price(Base):
    __tablename__ = "prices"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id: Mapped[str] = mapped_column(String(36), ForeignKey("products.id"), index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    currency: Mapped[str] = mapped_column(String(8), default="IRR")
    channel: Mapped[str] = mapped_column(String(32), default="retail", index=True)
    effective_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    effective_to: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="active", index=True)
    is_authoritative: Mapped[bool] = mapped_column(Boolean, default=True)
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    product: Mapped[Product] = relationship(back_populates="prices")


class PriceHistory(Base):
    __tablename__ = "price_history"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id: Mapped[str] = mapped_column(String(36), ForeignKey("products.id"), index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    currency: Mapped[str] = mapped_column(String(8), default="IRR")
    channel: Mapped[str] = mapped_column(String(32), default="retail")
    effective_from: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    changed_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ShippingMethod(Base):
    __tablename__ = "shipping_methods"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    title_json: Mapped[str] = mapped_column(Text)
    description_json: Mapped[str] = mapped_column(Text, default="{}")
    channel: Mapped[str] = mapped_column(String(32), default="retail", index=True)
    base_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    per_kg_cost: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    currency: Mapped[str] = mapped_column(String(8), default="IRR")
    countries_json: Mapped[str] = mapped_column(Text, default='["IR"]')
    min_days: Mapped[int] = mapped_column(Integer, default=1)
    max_days: Mapped[int] = mapped_column(Integer, default=7)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
