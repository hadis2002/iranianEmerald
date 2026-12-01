from datetime import datetime, timezone

UTC = timezone.utc
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import BadRequestError, NotFoundError
from app.models import Packaging, Price, Product, SalesChannel, ShippingMethod
from app.schemas.common import CartItemIn
from app.utils.helpers import loads, money, price_for_weight


async def get_product(db: AsyncSession, slug: str = "damghan-baklava") -> Product:
    product = await db.scalar(select(Product).where(Product.slug == slug, Product.is_active.is_(True)))
    if not product:
        raise NotFoundError("Product not found")
    return product


async def get_packaging(db: AsyncSession, code: str, channel: str) -> Packaging:
    pack = await db.scalar(select(Packaging).where(Packaging.code == code, Packaging.is_active.is_(True)))
    if not pack:
        raise NotFoundError("Packaging option not found")
    channels = loads(pack.allowed_channels_json, [])
    if channel not in channels:
        raise BadRequestError("This packaging is not available for the selected sales channel")
    return pack


async def current_retail_price(db: AsyncSession, product_id: str, currency: str = "IRR") -> Price:
    now = datetime.now(UTC)
    prices = (
        await db.scalars(
            select(Price)
            .where(
                Price.product_id == product_id,
                Price.channel == SalesChannel.RETAIL.value,
                Price.currency == currency,
                Price.status.in_(["active", "scheduled"]),
                Price.is_authoritative.is_(True),
            )
            .order_by(Price.effective_from.desc())
        )
    ).all()
    for price in prices:
        start = price.effective_from.replace(tzinfo=UTC)
        end = price.effective_to.replace(tzinfo=UTC) if price.effective_to else None
        if start <= now and (end is None or end > now) and price.status == "active":
            return price
    raise BadRequestError("No active retail price is configured")


def validate_item_rules(pack: Packaging, weight_g: int, quantity: int, *, basis: str = "both") -> None:
    min_kg = pack.min_weight_g / 1000
    max_kg = pack.max_weight_g / 1000
    if basis in {"quantity", "both"} and (quantity < pack.min_qty or quantity > pack.max_qty):
        raise BadRequestError(
            f"Quantity must be between {pack.min_qty} and {pack.max_qty}",
            code="invalid_quantity",
            details={"field": "quantity", "min": pack.min_qty, "max": pack.max_qty},
        )
    if basis in {"weight", "both"} and (weight_g < pack.min_weight_g or weight_g > pack.max_weight_g):
        raise BadRequestError(
            f"Weight must be between {min_kg:g} and {max_kg:g} kg",
            code="invalid_weight",
            details={"field": "weight_kg", "min": min_kg, "max": max_kg},
        )


async def quote_cart(
    db: AsyncSession,
    items: list[CartItemIn],
    shipping_code: str | None = None,
    country: str = "IR",
    channel: str = "retail",
) -> dict:
    if not items:
        raise BadRequestError("Cart is empty")
    quoted = []
    subtotal = Decimal("0")
    total_kg = Decimal("0")
    for item in items:
        product = await get_product(db, item.product_slug)
        pack = await get_packaging(db, item.packaging_code, channel)
        validate_item_rules(pack, item.weight_g, item.quantity)
        price = await current_retail_price(db, product.id)
        extra = money(pack.extra_price)
        line = price_for_weight(money(price.amount), item.weight_g, item.quantity, extra)
        subtotal += line
        total_kg += Decimal(item.weight_g) * Decimal(item.quantity) / Decimal(1000)
        quoted.append(
            {
                "product_id": product.id,
                "product_slug": product.slug,
                "packaging_id": pack.id,
                "packaging_code": pack.code,
                "weight_g": item.weight_g,
                "quantity": item.quantity,
                "unit_price_per_kg": str(money(price.amount)),
                "packaging_extra": str(extra),
                "line_total": str(line),
                "currency": price.currency,
            }
        )
    shipping_cost = Decimal("0")
    shipping = None
    if shipping_code:
        shipping = await db.scalar(
            select(ShippingMethod).where(
                ShippingMethod.code == shipping_code,
                ShippingMethod.is_active.is_(True),
                ShippingMethod.channel == channel,
            )
        )
        if not shipping:
            raise NotFoundError("Shipping method not found")
        countries = loads(shipping.countries_json, [])
        if countries and country not in countries and "*" not in countries:
            raise BadRequestError("Shipping method is not available for this destination")
        shipping_cost = money(money(shipping.base_cost) + money(shipping.per_kg_cost) * total_kg)
    total = money(subtotal + shipping_cost)
    return {
        "items": quoted,
        "subtotal": str(money(subtotal)),
        "shipping_cost": str(shipping_cost),
        "shipping_base": str(money(shipping.base_cost)) if shipping else "0.00",
        "shipping_per_kg": str(money(shipping.per_kg_cost)) if shipping else "0.00",
        "shipping_kg": str(money(total_kg)),
        "discount": "0.00",
        "total": str(total),
        "currency": quoted[0]["currency"] if quoted else "IRR",
        "shipping": {"code": shipping.code, "id": shipping.id, "title": None} if shipping else None,
    }
