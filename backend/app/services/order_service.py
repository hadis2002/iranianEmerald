from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import Order, OrderItem, OrderStatus
from app.services.notify import emit
from app.schemas.common import CheckoutIn
from app.services.pricing_service import get_product, quote_cart
from app.utils.helpers import dumps, generate_number, random_token


async def create_retail_order(db: AsyncSession, payload: CheckoutIn, user_id: str | None) -> Order:
    if payload.idempotency_key:
        from sqlalchemy import select

        existing = await db.scalar(select(Order).where(Order.idempotency_key == payload.idempotency_key))
        if existing:
            return existing
    quote = await quote_cart(
        db,
        payload.items,
        shipping_code=payload.shipping_code,
        country=payload.address.country,
        channel="retail",
    )
    order = Order(
        order_number=generate_number("DMG"),
        tracking_token=random_token(24),
        user_id=user_id,
        channel="retail",
        status=OrderStatus.PENDING_CONFIRMATION.value,
        guest_email=str(payload.guest_email) if payload.guest_email else payload.customer.get("email"),
        customer_json=dumps(payload.customer),
        address_json=dumps(payload.address.model_dump()),
        subtotal=quote["subtotal"],
        shipping_cost=quote["shipping_cost"],
        discount=quote["discount"],
        total=quote["total"],
        currency=quote["currency"],
        shipping_method_id=quote["shipping"]["id"] if quote["shipping"] else None,
        notes=payload.notes,
        idempotency_key=payload.idempotency_key,
    )
    db.add(order)
    await db.flush()
    for item in quote["items"]:
        product = await get_product(db, item["product_slug"])
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=item["product_id"],
                packaging_id=item["packaging_id"],
                weight_g=item["weight_g"],
                quantity=item["quantity"],
                unit_price_per_kg=item["unit_price_per_kg"],
                packaging_extra=item["packaging_extra"],
                line_total=item["line_total"],
                product_snapshot_json=dumps(
                    {
                        "name": product.name_json,
                        "sku": product.sku,
                        "packaging_code": item["packaging_code"],
                    }
                ),
            )
        )
    await db.commit()
    await db.refresh(order)
    await emit(
        db,
        "OrderCreated",
        user_id=user_id,
        user_email=order.guest_email,
        user_phone=payload.customer.get("phone"),
        title="Order registered",
        body=f"Order {order.order_number} was created. Total {order.total} {order.currency}.",
        notify_admins=True,
        data={"order": order.order_number},
    )
    return order


async def serialize_order(order: Order, include_token: bool = False) -> dict:
    from app.utils.helpers import loads

    data = {
        "id": order.id,
        "order_number": order.order_number,
        "channel": order.channel,
        "status": order.status,
        "subtotal": str(order.subtotal),
        "shipping_cost": str(order.shipping_cost),
        "discount": str(order.discount),
        "total": str(order.total),
        "currency": order.currency,
        "tracking_number": order.tracking_number,
        "customer": loads(order.customer_json, {}),
        "address": loads(order.address_json, {}),
        "notes": order.notes,
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "items": [
            {
                "id": item.id,
                "weight_g": item.weight_g,
                "quantity": item.quantity,
                "unit_price_per_kg": str(item.unit_price_per_kg),
                "line_total": str(item.line_total),
                "snapshot": loads(item.product_snapshot_json, {}),
            }
            for item in (order.items or [])
        ],
        "payments": [
            {
                "id": payment.id,
                "provider": payment.provider,
                "status": payment.status,
                "amount": str(payment.amount),
                "track_id": payment.track_id,
                "ref_number": payment.ref_number,
                "receipt_name": payment.receipt_name,
                "has_receipt": bool(payment.receipt_path),
                "review_note": payment.review_note,
            }
            for payment in (order.payments or [])
        ],
        "bank": {
            "name": settings.bank_name,
            "holder": settings.bank_holder,
            "card_number": settings.bank_card_number,
            "sheba": settings.bank_sheba,
        },
    }
    if include_token:
        data["tracking_token"] = order.tracking_token
    return data
