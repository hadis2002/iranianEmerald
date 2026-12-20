import json
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, File, Form, UploadFile
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.config import settings
from app.deps import CurrentUser, DbSession, OptionalUser
from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.models import Order
from app.models.enums import PaymentStatus
from app.schemas.common import CheckoutIn, TrackIn
from app.services.order_service import create_retail_order, serialize_order
from app.services.payment_service import start_payment, submit_receipt

router = APIRouter(tags=["orders"])


async def _checkout_response(db: DbSession, order: Order) -> dict:
    order = await db.scalar(
        select(Order).options(selectinload(Order.items), selectinload(Order.payments)).where(Order.id == order.id)
    )
    payment = await start_payment(db, order.id)
    data = await serialize_order(order, include_token=True)
    data["payment"] = payment
    return data


@router.post("/checkout")
async def checkout(payload: CheckoutIn, db: DbSession, user: OptionalUser):
    if settings.app_env != "test":
        raise BadRequestError(
            "Retail checkout requires a payment receipt. Use POST /api/v1/checkout/complete with multipart form data.",
            code="receipt_required",
            details={"field": "receipt"},
        )
    order = await create_retail_order(db, payload, user.id if user else None)
    return await _checkout_response(db, order)


@router.post("/checkout/complete")
async def checkout_complete(
    db: DbSession,
    user: OptionalUser,
    payload: str = Form(...),
    receipt: UploadFile = File(...),
    reference: str = Form(..., min_length=4, max_length=80),
    paid_on: date | None = Form(None),
    declared_amount: Decimal | None = Form(None, gt=0, decimal_places=0, max_digits=14),
):
    if not receipt.filename:
        raise BadRequestError("Receipt file is required", code="receipt_required", details={"field": "receipt"})
    try:
        data = CheckoutIn.model_validate(json.loads(payload))
    except (ValidationError, json.JSONDecodeError) as exc:
        raise BadRequestError("Invalid checkout payload", code="validation_error") from exc
    content = await receipt.read(settings.max_upload_mb * 1024 * 1024 + 1)

    order = await create_retail_order(db, data, user.id if user else None, with_receipt=True)

    async def load_order(order_id: str) -> Order:
        result = await db.execute(
            select(Order)
            .options(selectinload(Order.items), selectinload(Order.payments))
            .where(Order.id == order_id)
            .execution_options(populate_existing=True)
        )
        row = result.scalar_one()
        return row

    order_row = await load_order(order.id)
    tx = next((p for p in order_row.payments if p.provider == "card_to_card" and p.status in {"success", "receipt_submitted"}), None)
    if tx and tx.status in {PaymentStatus.SUCCESS.value, PaymentStatus.RECEIPT_SUBMITTED.value} and tx.receipt_path:
        return await serialize_order(order_row, include_token=True)
    await submit_receipt(
        db, order=order_row, filename=receipt.filename, content=content,
        reference=reference, paid_on=paid_on, declared_amount=declared_amount, user_id=user.id if user else None,
    )
    order_row = await load_order(order.id)
    return await serialize_order(order_row, include_token=True)


@router.get("/orders/by-number/{order_number}")
async def order_by_number(order_number: str, db: DbSession, user: CurrentUser):
    order = await db.scalar(
        select(Order).options(selectinload(Order.items), selectinload(Order.payments)).where(Order.order_number == order_number)
    )
    if not order:
        raise NotFoundError("Order not found")
    if user.role != "admin" and order.user_id != user.id:
        raise ForbiddenError("You cannot access this order")
    return await serialize_order(order)


@router.get("/orders")
async def my_orders(db: DbSession, user: CurrentUser):
    rows = (
        await db.scalars(
            select(Order)
            .options(selectinload(Order.items), selectinload(Order.payments))
            .where(Order.user_id == user.id)
            .order_by(Order.created_at.desc())
        )
    ).all()
    return [await serialize_order(row) for row in rows]


@router.get("/orders/{order_id}")
async def order_detail(order_id: str, db: DbSession, user: CurrentUser):
    order = await db.scalar(
        select(Order).options(selectinload(Order.items), selectinload(Order.payments)).where(Order.id == order_id)
    )
    if not order:
        raise NotFoundError("Order not found")
    if user.role != "admin" and order.user_id != user.id:
        raise ForbiddenError("You cannot access this order")
    return await serialize_order(order, internal=user.role == "admin")


@router.post("/orders/{order_id}/receipt")
async def upload_receipt(
    order_id: str,
    db: DbSession,
    user: OptionalUser,
    file: UploadFile = File(...),
    reference: str = Form(..., min_length=4, max_length=80),
    paid_on: date | None = Form(None),
    declared_amount: Decimal | None = Form(None, gt=0, decimal_places=0, max_digits=14),
    tracking_token: str | None = Form(None),
):
    order = await db.scalar(select(Order).execution_options(populate_existing=True).options(selectinload(Order.items), selectinload(Order.payments)).where(Order.id == order_id))
    if not order:
        raise NotFoundError("Order not found")
    authenticated = user and (user.role == "admin" or order.user_id == user.id)
    if not authenticated and (order.user_id is not None or not tracking_token or tracking_token != order.tracking_token):
        raise ForbiddenError()
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    await submit_receipt(db, order=order, filename=file.filename or "receipt.jpg", content=content, reference=reference, paid_on=paid_on, declared_amount=declared_amount, user_id=user.id if user else None)
    order = await db.scalar(select(Order).execution_options(populate_existing=True).options(selectinload(Order.items), selectinload(Order.payments)).where(Order.id == order_id))
    if not authenticated:
        return tracking_view(order)
    return await serialize_order(order, include_token=True)


@router.post("/orders/track")
async def track_order(payload: TrackIn, db: DbSession):
    order = await db.scalar(
        select(Order)
        .options(selectinload(Order.items), selectinload(Order.payments))
        .where(Order.order_number == payload.order_number, Order.tracking_token == payload.tracking_token)
    )
    if not order:
        raise NotFoundError("Order not found")
    return tracking_view(order)


def tracking_view(order: Order):
    # A tracking link is transferable. Never expose the full buyer or settlement record.
    return {
        "id": order.id, "order_number": order.order_number, "status": order.status,
        "tracking_number": order.tracking_number, "total": str(order.total), "currency": order.currency,
        "items": [{"weight_g": i.weight_g, "quantity": i.quantity} for i in order.items],
        "payments": [
            {"provider": p.provider, "status": p.status, "has_receipt": bool(p.receipt_path)}
            for p in sorted(order.payments, key=lambda p: p.created_at, reverse=True)
        ],
    }
