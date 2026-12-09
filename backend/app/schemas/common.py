from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MessageOut(APIModel):
    message: str
    code: str = "ok"


class TokenOut(APIModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: "UserOut"


class UserOut(APIModel):
    id: str
    email: EmailStr | None = None
    phone: str | None = None
    first_name: str
    last_name: str
    company: str | None = None
    role: str
    locale: str
    preferred_currency: str
    is_email_verified: bool
    is_phone_verified: bool = False
    avatar_url: str | None = None
    birth_date: date | None = None
    country: str | None = None
    auth_provider: str = "password"
    has_password: bool = True
    has_google: bool = False


def _strong_password(value: str) -> str:
    if value.isdigit() or value.isalpha():
        raise ValueError("Password must include letters and numbers")
    return value


def _strip_email(value: object) -> object:
    if isinstance(value, str):
        return value.strip()
    return value


class RegisterIn(APIModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    first_name: str = Field(min_length=1, max_length=120)
    last_name: str = Field(min_length=1, max_length=120)
    phone: str | None = None
    locale: str = "fa"

    @field_validator("email", mode="before")
    @classmethod
    def clean_email(cls, value: object) -> object:
        return _strip_email(value)

    @field_validator("password")
    @classmethod
    def strong_enough(cls, value: str) -> str:
        return _strong_password(value)

    @field_validator("phone")
    @classmethod
    def clean_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


class LoginIn(APIModel):
    email: EmailStr
    password: str

    @field_validator("email", mode="before")
    @classmethod
    def clean_email(cls, value: object) -> object:
        return _strip_email(value)


class ForgotPasswordIn(APIModel):
    email: EmailStr
    ttl_seconds: int | None = Field(default=None, ge=0, le=7200)

    @field_validator("email", mode="before")
    @classmethod
    def clean_email(cls, value: object) -> object:
        return _strip_email(value)


class ResetPasswordIn(APIModel):
    token: str
    password: str = Field(min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def strong_enough(cls, value: str) -> str:
        return _strong_password(value)


class ChangePasswordIn(APIModel):
    current_password: str | None = None
    new_password: str = Field(min_length=8, max_length=128)

    @field_validator("new_password")
    @classmethod
    def strong_enough(cls, value: str) -> str:
        return _strong_password(value)


class ProfileUpdateIn(APIModel):
    first_name: str | None = None
    last_name: str | None = None
    company: str | None = None
    locale: str | None = None
    preferred_currency: str | None = None
    birth_date: date | None = None
    country: str | None = None


class AddressIn(APIModel):
    label: str = Field(default="Home", min_length=1, max_length=80)
    full_name: str
    phone: str
    country: str = "IR"
    city: str
    province: str | None = None
    postal_code: str | None = None
    line1: str
    line2: str | None = None
    delivery_instructions: str | None = None
    is_default: bool = False


class OtpRequestIn(APIModel):
    channel: Literal["email", "phone"]
    destination: str = Field(min_length=5, max_length=255)
    purpose: Literal["sign_in", "link_identity"] = "sign_in"
    locale: str = "fa"


class OtpVerifyIn(APIModel):
    challenge_id: str
    code: str = Field(pattern=r"^\d{6}$")


class OtpCompleteProfileIn(APIModel):
    registration_token: str
    first_name: str = Field(default="", max_length=120)
    last_name: str = Field(default="", max_length=120)
    locale: str = "fa"


class PendingIdentityIn(APIModel):
    pending_token: str


class PreferencesIn(APIModel):
    interface_locale: Literal["fa", "en"] = "fa"
    message_locale: Literal["fa", "en"] = "fa"
    email_transactional: bool = True
    in_app_transactional: bool = True
    marketing_email: bool = False
    newsletter: bool = False
    product_recommendations: bool = False
    cart_reminders: bool = False


class EmailLanguagePreferenceIn(APIModel):
    email_language: Literal["auto", "fa", "en"]


class CartItemIn(APIModel):
    product_slug: str = "damghan-baklava"
    packaging_code: str
    weight_g: int = Field(gt=0, le=50000)
    quantity: int = Field(gt=0, le=100)


class PriceQuoteIn(APIModel):
    items: list[CartItemIn]
    shipping_code: str | None = None
    country: str = "IR"
    channel: str = "retail"


class CheckoutIn(APIModel):
    items: list[CartItemIn]
    customer: dict[str, Any]
    address: AddressIn
    shipping_code: str
    notes: str | None = None
    idempotency_key: str | None = None
    guest_email: EmailStr | None = None


class TrackIn(APIModel):
    order_number: str
    tracking_token: str


def _resolve_basis(values: "WholesaleRequestIn | ExportRequestIn") -> None:
    if values.weight_kg is not None:
        kg = Decimal(str(values.weight_kg))
        if kg <= 0:
            raise ValueError("weight_kg must be greater than 0")
        values.weight_g = int((kg * 1000).to_integral_value())
    if values.order_basis == "weight":
        if not values.weight_g or values.weight_g <= 0:
            raise ValueError("weight_kg is required for weight-based orders")
        if not values.quantity:
            values.quantity = 1
    else:
        if not values.quantity or values.quantity <= 0:
            raise ValueError("quantity is required for quantity-based orders")
        if not values.weight_g:
            values.weight_g = 0


class WholesaleRequestIn(APIModel):
    name: str
    company: str
    email: EmailStr
    phone: str
    country: str
    province: str = ""
    city: str
    address_line: str = ""
    buyer_type: str = "distributor"
    product_slug: str = "damghan-baklava"
    packaging_code: str
    order_basis: Literal["weight", "quantity"] = "weight"
    weight_g: int | None = None
    weight_kg: Decimal | None = None
    quantity: int | None = None
    destination: str = ""
    delivery_requirements: str | None = None
    desired_delivery_date: str | None = None
    notes: str | None = None

    @model_validator(mode="after")
    def resolve_measure(self) -> "WholesaleRequestIn":
        _resolve_basis(self)
        if not self.destination:
            self.destination = ", ".join(part for part in (self.city, self.province, self.country) if part)
        return self


class ExportRequestIn(APIModel):
    contact_name: str
    company: str
    email: EmailStr
    phone: str
    country: str
    province: str = ""
    city: str
    address_line: str = ""
    product_slug: str = "damghan-baklava"
    packaging_code: str
    order_basis: Literal["weight", "quantity"] = "weight"
    weight_g: int | None = None
    weight_kg: Decimal | None = None
    quantity: int | None = None
    currency: str = "USD"
    destination: str = ""
    shipping_requirements: str | None = None
    desired_delivery_date: str | None = None
    additional_requirements: str | None = None

    @model_validator(mode="after")
    def resolve_measure(self) -> "ExportRequestIn":
        _resolve_basis(self)
        if not self.destination:
            self.destination = ", ".join(part for part in (self.city, self.province, self.country) if part)
        return self


class QuoteCreateIn(APIModel):
    unit_price: Decimal
    discount: Decimal = Decimal("0")
    shipping: Decimal = Decimal("0")
    additional_costs: Decimal = Decimal("0")
    currency: str = "IRR"
    expiry: datetime | None = None
    notes: str | None = None
    terms: str | None = None


class RevisionIn(APIModel):
    message: str = Field(min_length=4, max_length=2000)


class TicketCreateIn(APIModel):
    category: str = "other"
    subject: str = Field(min_length=3, max_length=255)
    message: str = Field(min_length=4)
    order_id: str | None = None
    guest_email: EmailStr | None = None


class TicketMessageIn(APIModel):
    body: str = ""
    sticker: str | None = None

    @model_validator(mode="after")
    def require_content(self) -> "TicketMessageIn":
        if not (self.body or "").strip() and not self.sticker:
            raise ValueError("Message body or sticker is required")
        return self


class RequestStatusIn(APIModel):
    status: str
    admin_notes: str | None = None
    quoted_price: Decimal | None = None


class ProformaCreateIn(APIModel):
    unit_price: Decimal | None = None
    shipping: Decimal = Decimal("0")
    discount: Decimal = Decimal("0")
    additional_costs: Decimal = Decimal("0")
    currency: str | None = None
    notes: str | None = None
    valid_days: int = 14


class FAQAskIn(APIModel):
    question: str = Field(min_length=2, max_length=500)
    locale: str = "fa"


class ContactIn(APIModel):
    name: str
    email: EmailStr
    phone: str | None = None
    subject: str
    message: str = Field(min_length=4)


class StatusIn(APIModel):
    status: str
    tracking_number: str | None = None
    note: str | None = None


class PriceCreateIn(APIModel):
    amount: Decimal
    currency: str = "IRR"
    channel: str = "retail"
    effective_from: datetime | None = None
    effective_to: datetime | None = None
    status: str = "active"
    note: str | None = None


class PackagingIn(APIModel):
    code: str | None = None
    title_json: dict[str, str]
    description_json: dict[str, str] = {}
    material_json: dict[str, str] = {}
    min_weight_g: int
    max_weight_g: int
    min_qty: int = 1
    max_qty: int = 50
    allowed_channels: list[str]
    extra_price: Decimal = Decimal("0")
    is_active: bool = True


class ShippingIn(APIModel):
    code: str | None = None
    title_json: dict[str, str]
    description_json: dict[str, str] = {}
    channel: str = "retail"
    base_cost: Decimal
    per_kg_cost: Decimal = Decimal("0")
    currency: str = "IRR"
    countries: list[str]
    min_days: int = 1
    max_days: int = 7
    is_active: bool = True


class ArticleIn(APIModel):
    slug: str
    title_json: dict[str, str]
    excerpt_json: dict[str, str] = {}
    body_json: dict[str, str]
    cover_image: str | None = None
    category_id: str | None = None
    is_published: bool = True


class FAQIn(APIModel):
    category: str = "general"
    question_json: dict[str, str]
    answer_json: dict[str, str]
    keywords: list[str] = []
    sort_order: int = 0
    is_active: bool = True


class HomepageSectionIn(APIModel):
    content_json: dict[str, Any]
    images_json: list[str] = []
    is_visible: bool = True


class PageIn(APIModel):
    title_json: dict[str, str]
    body_json: dict[str, str]
    seo_json: dict[str, Any] = {}
    is_published: bool = True


class ProductIn(APIModel):
    name_json: dict[str, str]
    description_json: dict[str, str]
    story_json: dict[str, str] = {}
    is_active: bool = True


class CategoryIn(APIModel):
    slug: str
    title_json: dict[str, str]


class SettingIn(APIModel):
    model_config = ConfigDict(extra="allow")


class UserAdminIn(APIModel):
    role: str | None = None
    is_active: bool | None = None
