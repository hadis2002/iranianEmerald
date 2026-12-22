"""Settlement invariants. All mutations hold the parent order lock until commit."""
from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.exceptions import BadRequestError, NotFoundError
from app.models import Order, PaymentTransaction, ProformaInvoice
from app.services.sales import Sale, check_total
from app.utils.helpers import dumps, generate_number, loads

OPEN = {"pending_confirmation", "payment_failed"}
TRANSITIONS = {
    "pending_confirmation": {"cancelled"}, "payment_failed": {"cancelled"},
    "awaiting_contract": {"cancelled"}, "confirmed": {"preparing"},
    "preparing": {"ready_to_ship"}, "ready_to_ship": {"shipped"}, "shipped": {"delivered"},
}


async def locked_order(db, order_id: str) -> Order:
    order = await db.scalar(select(Order).where(Order.id == order_id)
                            .options(selectinload(Order.payments), selectinload(Order.items))
                            .with_for_update().execution_options(populate_existing=True))
    if not order:
        raise NotFoundError("Order not found")
    return order


async def payable(db, order: Order, provider: str) -> dict:
    trade = loads(order.trade_json, {})
    sale = Sale(order.channel, loads(order.address_json, {}).get("country"))
    await sale.check_open(db)
    check_total(order.total, order.currency)
    if trade.get("cancellation", {}).get("state") in {"requested", "refund_due"}:
        raise BadRequestError("Cancellation pending")
    if (trade.get("proforma_until") and datetime.fromisoformat(trade["proforma_until"]) <= datetime.now(UTC)
            and not any(p.status == "receipt_submitted" for p in order.payments)):
        raise BadRequestError("Payment window expired")
    if order.status not in OPEN or order.currency != sale.currency:
        raise BadRequestError("Payment unavailable")
    if sale.foreign != (provider == "crypto") or (sale.review and not trade.get("proforma_id")):
        raise BadRequestError("Incorrect payment route or missing approved proforma")
    if sale.contract and trade.get("contract_status") != "signed":
        raise BadRequestError("Signed contract required")
    if any(p.status == "success" for p in order.payments):
        raise BadRequestError("Order already paid")
    return trade


def issue_invoice(db, order: Order, tx: PaymentTransaction, trade: dict):
    lines = [{"weight_g": i.weight_g, "quantity": i.quantity, "unit_price": str(i.unit_price_per_kg),
              "packaging_code": loads(i.product_snapshot_json, {}).get("packaging_code"),
              "packaging_title": loads(i.product_snapshot_json, {}).get("packaging_title"),
              "packaging_extra": str(i.packaging_extra), "line_total": str(i.line_total)} for i in order.items]
    number = generate_number("CI" if order.channel == "export" else "INV")
    details = {k: trade.get(k) for k in ("seller", "proforma", "incoterm", "named_place", "terms", "crypto", "transport_mode", "agreement")}
    details.update(template_version=trade.get("consent", {}).get("version"),
                   order=order.order_number, payment=tx.provider, reference=tx.ref_number,
                   address=loads(order.address_json, {}))
    trade["invoice_id"] = str(uuid4())
    db.add(ProformaInvoice(
        id=trade["invoice_id"],
        order_id=order.id, request_id=order.id, quote_id=order.quote_id, user_id=order.user_id,
        kind=order.channel, status="final", number=number, base_number=number, version=1,
        customer_json=order.customer_json, items_json=dumps(lines), details_json=dumps(details),
        unit_price=order.items[0].unit_price_per_kg, shipping=order.shipping_cost,
        additional_costs=Decimal(trade.get("additional_costs", "0")), subtotal=order.subtotal,
        total=order.total, currency=order.currency, notes=order.notes,
    ))
    trade["invoice"] = number
    order.trade_json = dumps(trade)


def transition(order: Order, payload):
    trade = loads(order.trade_json, {})
    if trade.get("cancellation", {}).get("state") in {"requested", "refund_due"}:
        raise BadRequestError("Resolve the cancellation first")
    if payload.status not in TRANSITIONS.get(order.status, set()):
        raise BadRequestError("Invalid status transition")
    if payload.status == "cancelled":
        if trade.get("contract"):
            trade["contract_status"] = trade["contract"]["state"] = "cancelled"
            order.trade_json = dumps(trade)
        if any(p.status in {"success", "receipt_submitted"} for p in order.payments):
            raise BadRequestError("Resolve payment first")
    elif not any(p.status == "success" and p.amount == order.total and p.currency == order.currency
                 for p in order.payments):
        raise BadRequestError("Full payment required")
    if payload.status == "shipped":
        today = datetime.now(UTC).date()
        if not (payload.tracking_number and payload.tracking_number.strip() and payload.batch
                and payload.batch.strip() and payload.produced_on and payload.expires_on
                and payload.produced_on <= today < payload.expires_on):
            raise BadRequestError("Shipment requires tracking, batch and valid dates")
        if order.currency == "USD" and not payload.clearance_checked:
            raise BadRequestError("Confirm shelf life and clearance documents")
        consent = trade.get("consent", {})
        delivery = payload.delivery_date or today
        if delivery < today or (payload.expires_on - delivery).days < (consent.get("remaining_days") or 1):
            raise BadRequestError("Insufficient shelf life at delivery")
        if consent.get("shelf_days") and (payload.expires_on - payload.produced_on).days > consent["shelf_days"]:
            raise BadRequestError("Expiry exceeds approved shelf life")
        if trade.get("required_documents") and not set(trade["required_documents"]).issubset(
            {doc["kind"] for doc in trade.get("documents", [])}
        ):
            raise BadRequestError("Shipment documents missing")
        trade["shipment"] = payload.model_dump(exclude_none=True, exclude={"note"})
        order.trade_json = dumps(trade)
        order.tracking_number = payload.tracking_number
    order.status = payload.status
