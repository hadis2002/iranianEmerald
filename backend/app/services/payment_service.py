import asyncio
from datetime import datetime, timezone

UTC = timezone.utc
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import settings
from app.exceptions import BadRequestError, ConflictError, NotFoundError
from app.models import Order, OrderStatus, PaymentStatus, PaymentTransaction
from app.notifications.email import send_order_tracking_email
from app.services.notify import emit
from app.utils.helpers import dumps, loads, money, random_token

UPLOAD_DIR = Path(__file__).resolve().parents[2] / "uploads" / "receipts"
ALLOWED_RECEIPT = {".jpg", ".jpeg", ".png", ".webp", ".pdf"}


def validate_receipt_content(filename: str, content: bytes) -> None:
    """Validate receipt bytes before persisting (shared by checkout and upload endpoints)."""
    suffix = Path(filename or "receipt.jpg").suffix.lower() or ".jpg"
    if suffix not in ALLOWED_RECEIPT:
        raise BadRequestError("Receipt must be an image or PDF", details={"field": "receipt"})
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise BadRequestError("Receipt is too large", details={"field": "receipt"})
    if not content:
        raise BadRequestError("Receipt file is empty", details={"field": "receipt"})
    if suffix in {".jpg", ".jpeg"} and not content.startswith(b"\xff\xd8"):
        raise BadRequestError("Receipt must be a valid JPEG image", details={"field": "receipt"})
    if suffix == ".png" and not content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise BadRequestError("Receipt must be a valid PNG image", details={"field": "receipt"})
    if suffix == ".pdf" and not content.startswith(b"%PDF"):
        raise BadRequestError("Receipt must be a valid PDF", details={"field": "receipt"})


def _bank() -> dict:
    return {
        "name": settings.bank_name,
        "holder": settings.bank_holder,
        "card_number": settings.bank_card_number,
        "sheba": settings.bank_sheba,
    }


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
    order = await db.scalar(select(Order).options(selectinload(Order.payments)).where(Order.id == order_id))
    if not order:
        raise NotFoundError("Order not found")
    if order.status == OrderStatus.CANCELLED.value:
        raise BadRequestError("Cancelled orders cannot be paid")
    existing = next((p for p in order.payments if p.status == PaymentStatus.SUCCESS.value), None)
    if existing:
        raise ConflictError("Order is already paid")
    pending = next((p for p in order.payments if p.status in {PaymentStatus.PENDING.value, PaymentStatus.RECEIPT_SUBMITTED.value}), None)
    if pending:
        return {
            "provider": "card_to_card",
            "pay_url": None,
            "track_id": pending.track_id,
            "transaction_id": pending.id,
            "bank": _bank(),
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
        "bank": _bank(),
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
) -> PaymentTransaction:
    if order.status in {OrderStatus.CANCELLED.value, OrderStatus.REJECTED.value}:
        raise BadRequestError("This order cannot accept a receipt")
    validate_receipt_content(filename, content)
    suffix = Path(filename or "receipt.jpg").suffix.lower() or ".jpg"
    tx = next((p for p in (order.payments or []) if p.provider == "card_to_card"), None)
    if not tx:
        started = await start_payment(db, order.id)
        tx = await db.scalar(select(PaymentTransaction).where(PaymentTransaction.id == started["transaction_id"]))
    if tx.status == PaymentStatus.SUCCESS.value:
        raise ConflictError("Payment is already approved")
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    stored = UPLOAD_DIR / f"{order.id}_{random_token(8)}{suffix}"
    await asyncio.to_thread(stored.write_bytes, content)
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


async def review_receipt(db: AsyncSession, order_id: str, action: str, admin_id: str, note: str | None = None) -> Order:
    order = await db.scalar(select(Order).options(selectinload(Order.items), selectinload(Order.payments)).where(Order.id == order_id))
    if not order:
        raise NotFoundError("Order not found")
    tx = next((p for p in order.payments if p.receipt_path), None)
    if not tx or not tx.receipt_path:
        raise BadRequestError("No receipt to review")
    if action == "approve":
        tx.status = PaymentStatus.SUCCESS.value
        tx.verified_at = datetime.now(UTC)
        tx.reviewer_id = admin_id
        tx.reviewed_at = datetime.now(UTC)
        tx.review_note = note
        order.status = OrderStatus.CONFIRMED.value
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
    if action == "approve":
        await send_order_tracking_email(order, db)
    return order


async def handle_callback(db: AsyncSession, track_id: str, success: str | None, status_code: str | None) -> Order:
    raise BadRequestError("Card-to-card payments are reviewed by an admin")


async def verify_payment(db: AsyncSession, track_id: str) -> Order:
    raise BadRequestError("Card-to-card payments are reviewed by an admin")
