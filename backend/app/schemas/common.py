from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

from app.services.media import PACKAGING_IMAGE_PATH
from app.services.publications import Business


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
    first_name: str | None = Field(default=None, max_length=120)
    last_name: str | None = Field(default=None, max_length=120)
    company: str | None = Field(default=None, max_length=180)
    locale: Literal["fa", "en", "ar", "tr"] | None = None
    preferred_currency: str | None = Field(default=None, max_length=8)
    birth_date: date | None = None
    country: str | None = Field(default=None, max_length=2)


class AddressIn(APIModel):
    label: str = Field(default="Home", min_length=1, max_length=80)
    full_name: str = Field(min_length=1, max_length=180)
    phone: str = Field(min_length=1, max_length=32)
    country: str = Field(default="IR", min_length=2, max_length=2)
    city: str = Field(min_length=1, max_length=120)
    province: str | None = Field(default=None, max_length=120)
    postal_code: str | None = Field(default=None, max_length=32)
    line1: str = Field(min_length=1, max_length=255)
    line2: str | None = Field(default=None, max_length=255)
    delivery_instructions: str | None = Field(default=None, max_length=2000)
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
    items: list[CartItemIn] = Field(min_length=1, max_length=50)
    shipping_code: str | None = None
    country: str = "IR"
    channel: str = "retail"


class CheckoutIn(APIModel):
    terms_version: int = Field(default=-1, ge=0)
    receiving_version: int | None = Field(default=None, ge=0)
    items: list[CartItemIn] = Field(min_length=1, max_length=50)
    customer: dict[str, Any]
    address: AddressIn
    shipping_code: str
    notes: str | None = None
    idempotency_key: str | None = Field(default=None, min_length=8, max_length=80)
    expected_total: Decimal | None = Field(default=None, gt=0)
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
    business: Business | None = None
    channel: Literal["retail", "wholesale"] = "wholesale"
    name: str = Field(min_length=1, max_length=180)
    company: str = Field(default="", max_length=180)
    email: EmailStr
    phone: str = Field(min_length=1, max_length=32)
    country: str = Field(min_length=2, max_length=2)
    province: str = Field(default="", max_length=120)
    city: str = Field(min_length=1, max_length=120)
    address_line: str = Field(default="", max_length=2000)
    buyer_type: str = Field(default="individual", max_length=64)
    product_slug: str = "damghan-baklava"
    packaging_code: str
    order_basis: Literal["weight", "quantity"] = "weight"
    weight_g: int | None = Field(default=None, gt=0)
    weight_kg: Decimal | None = Field(default=None, gt=0, le=100000, decimal_places=3)
    quantity: int | None = Field(default=None, gt=0)
    destination: str = Field(default="", max_length=255)
    delivery_requirements: str | None = Field(default=None, max_length=4000)
    desired_delivery_date: str | None = Field(default=None, max_length=32)
    notes: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def resolve_measure(self) -> "WholesaleRequestIn":
        _resolve_basis(self)
        if not self.destination:
            self.destination = ", ".join(part for part in (self.city, self.province, self.country) if part)
        return self


class ExportRequestIn(APIModel):
    business: Business | None = None
    contact_name: str = Field(min_length=1, max_length=180)
    company: str = Field(max_length=180)
    email: EmailStr
    phone: str = Field(min_length=1, max_length=32)
    country: str = Field(min_length=2, max_length=2)
    province: str = Field(default="", max_length=120)
    city: str = Field(min_length=1, max_length=120)
    address_line: str = Field(default="", max_length=2000)
    product_slug: str = "damghan-baklava"
    packaging_code: str
    order_basis: Literal["weight", "quantity"] = "weight"
    weight_g: int | None = Field(default=None, gt=0)
    weight_kg: Decimal | None = Field(default=None, gt=0, le=100000, decimal_places=3)
    quantity: int | None = Field(default=None, gt=0)
    currency: Literal["USD"] = "USD"
    destination: str = Field(default="", max_length=255)
    shipping_requirements: str | None = Field(default=None, max_length=4000)
    desired_delivery_date: str | None = Field(default=None, max_length=32)
    additional_requirements: str | None = Field(default=None, max_length=4000)

    @model_validator(mode="after")
    def resolve_measure(self) -> "ExportRequestIn":
        _resolve_basis(self)
        if not self.destination:
            self.destination = ", ".join(part for part in (self.city, self.province, self.country) if part)
        return self


class QuoteCreateIn(APIModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    unit_price: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    discount: Decimal = Field(default=Decimal(0), ge=0, le=0)
    shipping: Decimal = Field(default=Decimal(0), ge=0, max_digits=14, decimal_places=2)
    additional_costs: Decimal = Field(default=Decimal(0), ge=0, max_digits=14, decimal_places=2)
    packaging_cost: Decimal = Field(default=Decimal(0), ge=0, max_digits=14, decimal_places=2)
    currency: Literal["IRR", "USD"] | None = None
    expiry: datetime | None = None
    valid_days: int = Field(default=14, ge=1, le=365)
    notes: str | None = Field(default=None, max_length=2000)
    terms: str | None = Field(default=None, max_length=12000)
    incoterm: Literal["EXW", "FCA", "CPT", "CIP", "DAP", "DPU", "DDP", "FAS", "FOB", "CFR", "CIF"] | None = None
    transport_mode: Literal["road", "air", "rail", "sea", "inland_waterway", "multimodal"] | None = None
    named_place: str | None = Field(default=None, min_length=2, max_length=250)
    reviewed: bool = False


class PaymentReviewIn(APIModel):
    action: Literal["approve", "reject"]
    note: str | None = Field(default=None, max_length=500)
    received: Decimal | None = Field(default=None, gt=0, max_digits=26, decimal_places=10)
    confirmations: int = Field(default=0, ge=0)
    verified: bool = False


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


class ProformaCreateIn(QuoteCreateIn):
    unit_price: Decimal | None = Field(default=None, gt=0, max_digits=14, decimal_places=2)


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
    tracking_number: str | None = Field(default=None, max_length=80)
    batch: str | None = Field(default=None, max_length=100)
    produced_on: date | None = None
    expires_on: date | None = None
    clearance_checked: bool = False
    carrier: str | None = Field(default=None, max_length=180)
    waybill: str | None = Field(default=None, max_length=120)
    delivery_date: date | None = None
    handling: str | None = Field(default=None, max_length=500)
    note: str | None = None


class PriceCreateIn(APIModel):
    amount: Decimal = Field(gt=0, decimal_places=2, max_digits=14)
    currency: str = "IRR"
    channel: str = "retail"
    effective_from: datetime | None = None
    effective_to: datetime | None = None
    status: Literal["active", "scheduled"] = "active"
    note: str | None = Field(default=None, max_length=255)


class PackageDetails(APIModel):
    net_weight_g: int | None = Field(default=None, gt=0, le=100_000_000)
    gross_weight_g: int | None = Field(default=None, gt=0, le=100_000_000)
    tare_g: int | None = Field(default=None, gt=0, le=100000)
    dimensions_cm: str = Field(default="", max_length=100)
    carton_cm: str = Field(default="", max_length=100)
    units_per_carton: int | None = Field(default=None, gt=0, le=100000)
    protection: str = Field(default="", max_length=500)

    @field_validator("net_weight_g", "gross_weight_g", "tare_g", "units_per_carton", mode="before")
    @classmethod
    def empty_measurement(cls, value):
        return None if value == "" else value

    @model_validator(mode="after")
    def check_weights(self):
        if self.net_weight_g is not None and self.gross_weight_g is not None:
            if self.gross_weight_g < self.net_weight_g:
                raise ValueError("Gross weight cannot be below net weight")
            if self.tare_g is not None and self.gross_weight_g != self.net_weight_g + self.tare_g:
                raise ValueError("Gross weight must include net and packaging weight")
        return self


class PackagingIn(APIModel):
    image: str | None = Field(default=None, pattern=PACKAGING_IMAGE_PATH, max_length=250)
    details: PackageDetails | None = None
    code: str | None = None
    title_json: dict[str, str]
    description_json: dict[str, str] = {}
    material_json: dict[str, str] = {}
    min_weight_g: int
    max_weight_g: int
    min_qty: int = 1
    max_qty: int = 50
    allowed_channels: list[Literal["retail", "retail_foreign", "wholesale", "wholesale_foreign", "export"]]
    extra_price: Decimal = Field(default=Decimal(0), ge=0, decimal_places=2, max_digits=12)

    @model_validator(mode="after")
    def check_ranges(self):
        if not (0 < self.min_qty <= self.max_qty and 0 < self.min_weight_g <= self.max_weight_g):
            raise ValueError("Invalid packaging limits")
        if self.is_active and not self.allowed_channels:
            raise ValueError("Select a sales channel")
        return self

    is_active: bool = True


class ShippingIn(APIModel):
    code: str | None = None
    title_json: dict[str, str]
    description_json: dict[str, str] = {}
    channel: str = "retail"
    base_cost: Decimal = Field(ge=0, decimal_places=2, max_digits=14)
    per_kg_cost: Decimal = Field(default=Decimal(0), ge=0, decimal_places=2, max_digits=14)
    currency: str = "IRR"
    countries: list[str] = Field(min_length=1, max_length=250)
    min_days: int = Field(default=1, ge=0, le=365)
    max_days: int = Field(default=7, ge=0, le=365)
    is_active: bool = True

    @model_validator(mode="after")
    def validate_route(self):
        if self.channel not in {"retail", "wholesale", "export"} or self.currency not in {"IRR", "USD"}:
            raise ValueError("Invalid channel or currency")
        if self.max_days < self.min_days:
            raise ValueError("Inconsistent delivery window")
        self.countries = list(dict.fromkeys(code.strip().upper() for code in self.countries))
        if any(c != "*" and not (len(c) == 2 and c.isascii() and c.isalpha()) for c in self.countries):
            raise ValueError("Destination must be a country code")
        if self.currency == "IRR" and any(n != n.to_integral_value() for n in (self.base_cost, self.per_kg_cost)):
            raise ValueError("Use whole rials")
        return self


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


PRODUCT_IMAGES = [
    "/images/product/" + filename for filename in (
        "damghan-baklava-gallery-v1.png", "damghan-baklava-macro-v1.png",
        "baklava-box.jpg", "baklava-detail.jpg", "baklava-hero.jpg", "baklava-cut.jpg",
    )
]


class ProductIn(APIModel):
    name_json: dict[str, str]
    description_json: dict[str, str]
    story_json: dict[str, str] | None = None
    images: list[str] | None = Field(default=None, max_length=4)
    is_active: bool = True

    @field_validator("images")
    @classmethod
    def validate_images(cls, images):
        if images is not None and (len(set(images)) != len(images) or any(image not in PRODUCT_IMAGES for image in images)):
            raise ValueError("Choose distinct images from the product gallery")
        return images


class CategoryIn(APIModel):
    slug: str
    title_json: dict[str, str]


class SettingIn(APIModel):
    model_config = ConfigDict(extra="allow")


class UserAdminIn(APIModel):
    role: str | None = None
    is_active: bool | None = None
