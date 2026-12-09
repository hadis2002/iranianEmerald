import json

from fastapi import APIRouter, File, Form, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.config import settings
from app.deps import CurrentUser, DbSession, OptionalUser
from app.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.models import Order
from app.models.enums import PaymentStatus
from app.schemas.common import CheckoutIn, TrackIn
from app.services.order_service import create_retail_order, serialize_order
from app.services.payment_service import start_payment, submit_receipt, validate_receipt_content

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
):
    if not receipt.filename:
        raise BadRequestError("Receipt file is required", code="receipt_required", details={"field": "receipt"})
    try:
        data = CheckoutIn.model_validate(json.loads(payload))
    except json.JSONDecodeError as exc:
        raise BadRequestError("Invalid checkout payload", code="validation_error") from exc
    content = await receipt.read()
    validate_receipt_content(receipt.filename or "receipt.jpg", content)

    order = await create_retail_order(db, data, user.id if user else None)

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
    await start_payment(db, order_row.id)
    order_row = await load_order(order.id)
    tx = next((p for p in (order_row.payments or []) if p.provider == "card_to_card"), None)
    if tx and tx.status in {PaymentStatus.SUCCESS.value, PaymentStatus.RECEIPT_SUBMITTED.value} and tx.receipt_path:
        return await serialize_order(order_row, include_token=True)
    try:
        await submit_receipt(
            db,
            order=order_row,
            filename=receipt.filename or "receipt.jpg",
            content=content,
            reference=None,
            user_id=user.id if user else None,
        )
    except ConflictError:
        pass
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
    return await serialize_order(order, include_token=user.role == "admin")


@router.post("/orders/{order_id}/receipt")
async def upload_receipt(
    order_id: str,
    db: DbSession,
    user: OptionalUser,
    file: UploadFile = File(...),
    reference: str | None = Form(None),
    tracking_token: str | None = Form(None),
):
    order = await db.scalar(select(Order).execution_options(populate_existing=True).options(selectinload(Order.items), selectinload(Order.payments)).where(Order.id == order_id))
    if not order:
        raise NotFoundError("Order not found")
    if user and user.role != "admin" and order.user_id not in {None, user.id}:
        raise ForbiddenError()
    if not user and (not tracking_token or tracking_token != order.tracking_token):
        raise ForbiddenError()
    content = await file.read()
    await submit_receipt(db, order=order, filename=file.filename or "receipt.jpg", content=content, reference=reference, user_id=user.id if user else None)
    order = await db.scalar(select(Order).execution_options(populate_existing=True).options(selectinload(Order.items), selectinload(Order.payments)).where(Order.id == order_id))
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
    return await serialize_order(order)
