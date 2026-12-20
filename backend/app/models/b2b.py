import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.user import utcnow


class WholesaleRequest(Base):
    __tablename__ = "wholesale_requests"
    details_json: Mapped[str | None] = mapped_column(Text)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    request_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    access_token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(180))
    company: Mapped[str] = mapped_column(String(180))
    email: Mapped[str] = mapped_column(String(255), index=True)
    phone: Mapped[str] = mapped_column(String(32))
    country: Mapped[str] = mapped_column(String(64))
    province: Mapped[str | None] = mapped_column(String(120), nullable=True)
    city: Mapped[str] = mapped_column(String(120))
    address_line: Mapped[str | None] = mapped_column(Text, nullable=True)
    channel: Mapped[str] = mapped_column(String(16), default="wholesale", server_default="wholesale")
    buyer_type: Mapped[str] = mapped_column(String(64), default="distributor")
    product_id: Mapped[str] = mapped_column(String(36), ForeignKey("products.id"))
    packaging_id: Mapped[str] = mapped_column(String(36), ForeignKey("packaging.id"))
    order_basis: Mapped[str] = mapped_column(String(16), default="weight")
    weight_g: Mapped[int] = mapped_column(Integer)
    quantity: Mapped[int] = mapped_column(Integer)
    destination: Mapped[str] = mapped_column(String(255))
    admin_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    converted_order_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    delivery_requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
    desired_delivery_date: Mapped[str | None] = mapped_column(String(32), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="submitted", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    quotes: Mapped[list["WholesaleQuote"]] = relationship(back_populates="request")


class WholesaleQuote(Base):
    __tablename__ = "wholesale_quotes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    quote_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    request_id: Mapped[str] = mapped_column(String(36), ForeignKey("wholesale_requests.id"), index=True)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    access_token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    current_version: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(32), default="draft", index=True)
    currency: Mapped[str] = mapped_column(String(8), default="IRR")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    request: Mapped[WholesaleRequest] = relationship(back_populates="quotes")
    versions: Mapped[list["WholesaleQuoteVersion"]] = relationship(
        back_populates="quote", cascade="all, delete-orphan"
    )


class WholesaleQuoteVersion(Base):
    __tablename__ = "wholesale_quote_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    quote_id: Mapped[str] = mapped_column(String(36), ForeignKey("wholesale_quotes.id"), index=True)
    version: Mapped[int] = mapped_column(Integer)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    discount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    shipping: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    additional_costs: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    expiry: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    terms: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    quote: Mapped[WholesaleQuote] = relationship(back_populates="versions")


class ExportRequest(Base):
    __tablename__ = "export_requests"
    details_json: Mapped[str | None] = mapped_column(Text)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    request_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    access_token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    contact_name: Mapped[str] = mapped_column(String(180))
    company: Mapped[str] = mapped_column(String(180))
    email: Mapped[str] = mapped_column(String(255), index=True)
    phone: Mapped[str] = mapped_column(String(32))
    country: Mapped[str] = mapped_column(String(64))
    province: Mapped[str | None] = mapped_column(String(120), nullable=True)
    city: Mapped[str] = mapped_column(String(120))
    address_line: Mapped[str | None] = mapped_column(Text, nullable=True)
    product_id: Mapped[str] = mapped_column(String(36), ForeignKey("products.id"))
    packaging_id: Mapped[str] = mapped_column(String(36), ForeignKey("packaging.id"))
    order_basis: Mapped[str] = mapped_column(String(16), default="weight")
    weight_g: Mapped[int] = mapped_column(Integer)
    quantity: Mapped[int] = mapped_column(Integer)
    admin_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    converted_order_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    currency: Mapped[str] = mapped_column(String(8), default="USD")
    destination: Mapped[str] = mapped_column(String(255))
    shipping_requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
    desired_delivery_date: Mapped[str | None] = mapped_column(String(32), nullable=True)
    additional_requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="submitted", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    quotes: Mapped[list["ExportQuote"]] = relationship(back_populates="request")


class ExportQuote(Base):
    __tablename__ = "export_quotes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    quote_number: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    request_id: Mapped[str] = mapped_column(String(36), ForeignKey("export_requests.id"), index=True)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    access_token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    current_version: Mapped[int] = mapped_column(Integer, default=1)
    status: Mapped[str] = mapped_column(String(32), default="draft", index=True)
    currency: Mapped[str] = mapped_column(String(8), default="USD")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    request: Mapped[ExportRequest] = relationship(back_populates="quotes")
    versions: Mapped[list["ExportQuoteVersion"]] = relationship(
        back_populates="quote", cascade="all, delete-orphan"
    )


class ExportQuoteVersion(Base):
    __tablename__ = "export_quote_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    quote_id: Mapped[str] = mapped_column(String(36), ForeignKey("export_quotes.id"), index=True)
    version: Mapped[int] = mapped_column(Integer)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    discount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    shipping: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    additional_costs: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    expiry: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    terms: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    quote: Mapped[ExportQuote] = relationship(back_populates="versions")


class ProformaInvoice(Base):
    __tablename__ = "proforma_invoices"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    number: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    order_id: Mapped[str | None] = mapped_column(ForeignKey("orders.id"), unique=True)
    details_json: Mapped[str | None] = mapped_column(Text)
    base_number: Mapped[str] = mapped_column(String(32), index=True)
    version: Mapped[int] = mapped_column(Integer, default=1)
    kind: Mapped[str] = mapped_column(String(16), index=True)
    request_id: Mapped[str] = mapped_column(String(36), index=True)
    quote_id: Mapped[str | None] = mapped_column(String(36), nullable=True, index=True)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True, index=True)
    customer_json: Mapped[str] = mapped_column(Text, default="{}")
    items_json: Mapped[str] = mapped_column(Text, default="[]")
    unit_price: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    shipping: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    discount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    additional_costs: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=Decimal("0"))
    subtotal: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    currency: Mapped[str] = mapped_column(String(8), default="IRR")
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="issued", index=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
