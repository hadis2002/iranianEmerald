import json
from decimal import Decimal

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import BadRequestError, ConflictError
from app.models import Order, OrderItem, OrderStatus
from app.schemas.common import CheckoutIn
from app.services.notify import emit
from app.services.pricing_service import quote_cart
from app.services.publications import check_market
from app.services.sales import Sale, snapshot
from app.services.settlement import TRANSITIONS
from app.utils.helpers import dumps, generate_number, loads, random_token, sha256


def fingerprint(payload: CheckoutIn) -> str:
    return sha256(json.dumps(payload.model_dump(mode="json"), sort_keys=True))


async def create_retail_order(db: AsyncSession, payload: CheckoutIn, user_id: str | None, *, with_receipt: bool = False) -> Order:
    key = None
    if not payload.shipping_code.strip():
        raise BadRequestError("Select a delivery method")
    if payload.idempotency_key:
        scope = user_id or "guest"
        key = sha256(f"{scope}:{payload.idempotency_key}")
        if db.get_bind().dialect.name == "postgresql":
            await db.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": int(key[:15], 16)})
        existing = await db.scalar(select(Order).where(Order.idempotency_key == key).with_for_update())
        if existing:
            previous = loads(existing.trade_json, {})
            if existing.user_id != user_id or previous.get("fingerprint") != fingerprint(payload):
                raise ConflictError("Checkout key already used")
            return existing
    if payload.shipping_code == "tehran-express" and (
        payload.address.city.strip().casefold() not in {"تهران", "tehran"}
        or (payload.address.province or "tehran").strip().casefold() not in {"تهران", "tehran"}
    ):
        raise BadRequestError("Delivery method unavailable for this city", details={"field": "shipping_code"})
    quote = await quote_cart(
        db,
        payload.items,
        shipping_code=payload.shipping_code,
        country=payload.address.country,
        channel="retail",
    )
    if payload.expected_total is not None and payload.expected_total != Decimal(quote["total"]):
        raise ConflictError("Price changed")
    trade = await snapshot(db, Sale("retail", payload.address.country))
    if payload.receiving_version is not None and payload.receiving_version != trade["receiving_version"]:
        raise ConflictError("Receiving details changed. Contact support before resubmitting.")
    if with_receipt:
        trade["consent"] = await check_market(db, Sale("retail", payload.address.country),
            sum(i.weight_g * i.quantity for i in payload.items), payload.terms_version)
    trade["fingerprint"] = fingerprint(payload)
    order = Order(
        trade_json=dumps(trade),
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
        idempotency_key=key,
    )
    db.add(order)
    await db.flush()
    for item in quote["items"]:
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
                        "name": item["name"],
                        "sku": item["sku"],
                        "packaging_code": item["packaging_code"],
                    }
                ),
            )
        )
    await db.flush()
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
        defer_commit=with_receipt,
    )
    return order


async def serialize_order(order: Order, include_token: bool = False, *, internal: bool = False) -> dict:
    trade = loads(order.trade_json, {})
    trade.pop("fingerprint", None)
    if not internal:
        if trade.get("contract_status") == "draft":
            trade.pop("contract", None)
        trade.pop("internal_notes", None)
    next_states = set(TRANSITIONS.get(order.status, set()))
    if any(p.status == "receipt_submitted" for p in order.payments):
        next_states.discard("cancelled")
    if trade.get("cancellation", {}).get("state") in {"requested", "refund_due"}:
        next_states.clear()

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
                "paid_on": loads(payment.raw_request, {}).get("paid_on") if payment.provider == "card_to_card" else None,
                "receipt_name": payment.receipt_name,
                "has_receipt": bool(payment.receipt_path),
                "review_note": payment.review_note,
            }
            for payment in sorted(order.payments or [], key=lambda p: p.created_at, reverse=True)
        ],
        "bank": trade.get("bank", {}),
        "trade": trade,
        "next_statuses": sorted(next_states),
    }
    if include_token:
        data["tracking_token"] = order.tracking_token
    return data
