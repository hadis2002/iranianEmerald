"""Copy purchase inputs only. Never reuse a price, payment, approval or shipment."""

from fastapi import APIRouter
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.deps import CurrentUser, DbSession
from app.exceptions import BadRequestError, NotFoundError
from app.models import Order
from app.services.pricing_service import get_packaging, validate_item_rules
from app.services.sales import Sale
from app.utils.helpers import loads

router = APIRouter(tags=["orders"])


@router.get("/orders/{order_id}/reorder")
async def reorder(order_id: str, db: DbSession, user: CurrentUser):
    order = await db.scalar(
        select(Order)
        .options(selectinload(Order.items))
        .where(Order.id == order_id, Order.user_id == user.id)
    )
    if not order:
        raise NotFoundError()
    address = loads(order.address_json, {})
    sale = Sale(
        order.channel,
        address.get("country") or ("IR" if order.currency == "IRR" else ""),
    )
    items = []
    for item in order.items:
        code = loads(item.product_snapshot_json, {}).get("packaging_code")
        if not code:
            raise BadRequestError("Choose a current package before reordering")
        pack = await get_packaging(db, code, sale.packaging_channel)
        validate_item_rules(pack, item.weight_g, item.quantity)
        items.append(
            {
                "product_slug": "damghan-baklava",
                "packaging_code": code,
                "weight_g": item.weight_g,
                "quantity": item.quantity,
            }
        )
    return {
        "channel": sale.channel,
        "country": sale.country,
        "review": sale.review,
        "items": items,
        "customer": loads(order.customer_json, {}),
        "address": address,
    }
