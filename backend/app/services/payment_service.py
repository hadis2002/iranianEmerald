import asyncio
import re
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.exceptions import BadRequestError, ConflictError
from app.models import AuditLog, Order, OrderStatus, PaymentStatus, PaymentTransaction
from app.notifications.email import send_order_tracking_email
from app.services.documents import validate_file
from app.services.notify import emit
from app.services.settlement import issue_invoice, locked_order, payable
from app.utils.helpers import dumps, loads, money, random_token, sha256

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads" / "receipts"


def serialize_payment(tx: PaymentTransaction) -> dict:
    return {
        "id": tx.id,
        "provider": tx.provider,
        "status": tx.status,
        "amount": str(tx.amount),
        "track_id": tx.track_id,
        "ref_number": tx.ref_number,
        "receipt_name": tx.receipt_name,
        "has_receipt": bool(tx.receipt_path),
        "review_note": tx.review_note,
        "reviewed_at": tx.reviewed_at.isoformat() if tx.reviewed_at else None,
    }


async def start_payment(db: AsyncSession, order_id: str) -> dict:
    order = await locked_order(db, order_id)
    trade = await payable(db, order, "card_to_card")
    pending = next((p for p in order.payments if p.status in {PaymentStatus.PENDING.value, PaymentStatus.RECEIPT_SUBMITTED.value}), None)
    if pending:
        return {
            "provider": "card_to_card",
            "pay_url": None,
            "track_id": pending.track_id,
            "transaction_id": pending.id,
            "bank": trade.get("bank", {}),
            "amount": str(order.total),
            "currency": order.currency,
        }
    tx = PaymentTransaction(
        order_id=order.id,
        provider="card_to_card",
        track_id=random_token(16),
        amount=money(order.total),
        currency=order.currency,
        status=PaymentStatus.PENDING.value,
        raw_request=dumps({"method": "card_to_card"}),
    )
    db.add(tx)
    await db.flush()
    await db.refresh(tx)
    return {
        "provider": "card_to_card",
        "pay_url": None,
        "track_id": tx.track_id,
        "transaction_id": tx.id,
        "bank": trade.get("bank", {}),
        "amount": str(order.total),
        "currency": order.currency,
    }


async def submit_receipt(
    db: AsyncSession,
    *,
    order: Order,
    filename: str,
    content: bytes,
    reference: str | None,
    user_id: str | None,
    paid_on: date | None = None,
    declared_amount: Decimal | None = None,
) -> PaymentTransaction:
    order = await locked_order(db, order.id)
    await payable(db, order, "card_to_card")
    if (paid_on is None) != (declared_amount is None) or (settings.app_env == "production" and not paid_on):
        raise BadRequestError("Both transfer date and amount are required")
    if paid_on and (paid_on > datetime.now(ZoneInfo("Asia/Tehran")).date() or declared_amount != order.total):
        raise BadRequestError("Check transfer date and amount")
    await asyncio.to_thread(validate_file, filename, content)
    suffix = Path(filename).suffix.lower()
    if any(p.status == "receipt_submitted" for p in order.payments):
        raise ConflictError("Receipt awaiting review")
    tx = next((p for p in order.payments if p.provider == "card_to_card" and p.status == "pending"), None)
    if not tx:
        tx = PaymentTransaction(order_id=order.id, provider="card_to_card", track_id=random_token(16),
                                amount=order.total, currency=order.currency)
        db.add(tx)
    if reference:
        if not re.fullmatch(r"[a-zA-Z0-9-]{4,80}", reference):
            raise BadRequestError("Invalid reference")
        tx.proof_key = sha256("bank:" + reference.upper())
        await flush_proof(db)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    stored = UPLOAD_DIR / f"{order.id}_{random_token(8)}{suffix}"
    await asyncio.to_thread(stored.write_bytes, content)
    tx.raw_request = dumps({"method": "card_to_card", "paid_on": paid_on.isoformat() if paid_on else None,
                            "declared_amount": str(declared_amount) if declared_amount else None})
    tx.receipt_path = str(stored)
    tx.receipt_name = Path(filename).name[:180]
    tx.ref_number = reference
    tx.status = PaymentStatus.RECEIPT_SUBMITTED.value
    await db.flush()
    await db.refresh(tx)
    await emit(
        db,
        "PaymentReceiptSubmitted",
        user_id=order.user_id or user_id,
        user_email=order.guest_email,
        user_phone=loads(order.customer_json, {}).get("phone"),
        title="Payment receipt submitted",
        body=f"Receipt uploaded for {order.order_number}.",
        notify_admins=True,
        telegram=True,
        data={"order": order.order_number, "transaction_id": tx.id},
        idempotency_key=f"receipt-submitted:{tx.id}",
    )
    return tx


async def flush_proof(db):
    try:
        await db.flush()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError("Payment reference unavailable") from exc


async def review_receipt(db: AsyncSession, order_id: str, review, admin_id: str) -> Order:
    order = await locked_order(db, order_id)
    action, note = review.action, review.note
    tx = next((p for p in order.payments if p.status == "receipt_submitted"), None)
    if not tx:
        if action == "approve" and any(p.status == "success" for p in order.payments):
            return order
        raise BadRequestError("No payment awaiting review")
    trade = await payable(db, order, tx.provider)
    if tx.amount != order.total or tx.currency != order.currency:
        raise BadRequestError("Payment mismatch")
    if tx.provider == "card_to_card" and not tx.receipt_path:
        raise BadRequestError("Receipt required")
    expected = order.total
    if tx.provider == "crypto":
        expected = Decimal(trade["crypto"]["amount"])
        if action == "approve" and review.confirmations < trade["crypto"]["confirmations"]:
            raise BadRequestError("Insufficient confirmations")
    if action == "approve" and (not review.verified or review.received != expected):
        raise BadRequestError("Verify actual receipt of the full amount")
    if action == "reject" and not (note or "").strip():
        raise BadRequestError("Reason required")
    tx.raw_verify = review.model_dump_json()
    db.add(AuditLog(actor_id=admin_id, entity_type="payment", entity_id=tx.id,
                    action=f"payment.{action}", after_json=tx.raw_verify))
    if action == "approve":
        tx.status = PaymentStatus.SUCCESS.value
        tx.verified_at = datetime.now(UTC)
        tx.reviewer_id = admin_id
        tx.reviewed_at = datetime.now(UTC)
        tx.review_note = note
        order.status = OrderStatus.CONFIRMED.value
        issue_invoice(db, order, tx, trade)
        await send_order_tracking_email(order, db, commit=False)
        event = "PaymentSucceeded"
        title = "Payment approved"
        body = f"Payment for {order.order_number} was approved."
    elif action == "reject":
        tx.status = PaymentStatus.FAILED.value
        tx.reviewer_id = admin_id
        tx.reviewed_at = datetime.now(UTC)
        tx.review_note = note
        order.status = OrderStatus.PAYMENT_FAILED.value
        event = "PaymentFailed"
        title = "Payment rejected"
        body = f"Payment for {order.order_number} was rejected."
    else:
        raise BadRequestError("Invalid review action", details={"field": "action"})
    await emit(
        db,
        event,
        user_id=order.user_id,
        user_email=order.guest_email,
        user_phone=loads(order.customer_json, {}).get("phone"),
        title=title,
        body=body,
        notify_admins=False,
        data={"order": order.order_number, "status": tx.status, "transaction_id": tx.id},
        idempotency_key=f"payment-review:{tx.id}:{tx.status}",
    )
    return order


async def handle_callback(db: AsyncSession, track_id: str, success: str | None, status_code: str | None) -> Order:
    raise BadRequestError("Card-to-card payments are reviewed by an admin")


async def verify_payment(db: AsyncSession, track_id: str) -> Order:
    raise BadRequestError("Card-to-card payments are reviewed by an admin")
