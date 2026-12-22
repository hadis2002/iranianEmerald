from fastapi import APIRouter
from sqlalchemy import select

from app.deps import DbSession
from app.models import Packaging, Product, ShippingMethod
from app.schemas.common import PriceQuoteIn
from app.services.pricing_service import get_product, quote_cart
from app.utils.helpers import loads, localized

router = APIRouter(tags=["catalog"])


def product_out(product: Product, locale: str) -> dict:
    return {
        "id": product.id,
        "slug": product.slug,
        "sku": product.sku,
        "name": localized(product.name_json, locale),
        "name_i18n": loads(product.name_json, {}),
        "description": localized(product.description_json, locale),
        "description_i18n": loads(product.description_json, {}),
        "story": localized(product.story_json, locale),
        "story_i18n": loads(product.story_json, {}),
        "ingredients": loads(product.ingredients_json, []),
        "features": loads(product.features_json, []),
        "images": loads(product.images_json, []),
    }


@router.get("/products")
async def list_products(db: DbSession, locale: str = "fa"):
    products = (await db.scalars(select(Product).where(Product.is_active.is_(True)))).all()
    return [product_out(item, locale) for item in products]


@router.get("/products/{slug}")
async def product_detail(slug: str, db: DbSession, locale: str = "fa"):
    product = await get_product(db, slug)
    return product_out(product, locale)


@router.get("/packaging")
async def list_packaging(db: DbSession, channel: str = "retail", locale: str = "fa"):
    rows = (await db.scalars(select(Packaging).where(Packaging.is_active.is_(True)).order_by(Packaging.sort_order))).all()
    result = []
    for pack in rows:
        channels = loads(pack.allowed_channels_json, [])
        if channel not in channels:
            continue
        result.append(
            {
                "id": pack.id,
                "code": pack.code,
                "title": localized(pack.title_json, locale),
                "title_i18n": loads(pack.title_json, {}),
                "image": pack.image,
                "description": localized(pack.description_json, locale),
                "material": localized(pack.material_json, locale),
                "min_weight_g": pack.min_weight_g,
                "max_weight_g": pack.max_weight_g,
                "min_qty": pack.min_qty,
                "max_qty": pack.max_qty,
                "extra_price": str(pack.extra_price),
                "details": loads(pack.details_json, {}),
                "channels": channels,
            }
        )
    return result


@router.get("/shipping")
async def list_shipping(db: DbSession, channel: str = "retail", country: str = "IR", locale: str = "fa"):
    rows = (await db.scalars(select(ShippingMethod).where(ShippingMethod.is_active.is_(True), ShippingMethod.channel == channel))).all()
    result = []
    for method in rows:
        countries = loads(method.countries_json, [])
        if countries and country not in countries and "*" not in countries:
            continue
        result.append(
            {
                "id": method.id,
                "code": method.code,
                "title": localized(method.title_json, locale),
                "description": localized(method.description_json, locale),
                "base_cost": str(method.base_cost),
                "per_kg_cost": str(method.per_kg_cost),
                "currency": method.currency,
                "min_days": method.min_days,
                "max_days": method.max_days,
            }
        )
    return result


@router.post("/pricing/quote")
async def price_quote(payload: PriceQuoteIn, db: DbSession):
    return await quote_cart(db, payload.items, payload.shipping_code, payload.country, payload.channel)


@router.post("/cart/validate")
async def validate_cart(payload: PriceQuoteIn, db: DbSession):
    return await quote_cart(db, payload.items, payload.shipping_code, payload.country, payload.channel)
