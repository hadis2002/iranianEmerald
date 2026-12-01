from fastapi import APIRouter, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.deps import AdminUser, DbSession, OptionalUser
from app.exceptions import NotFoundError
from app.models import ExportQuote, ExportRequest, WholesaleQuote, WholesaleRequest
from app.models.b2b import ProformaInvoice
from app.schemas.common import ExportRequestIn, QuoteCreateIn, RevisionIn, WholesaleRequestIn
from app.services.b2b_service import (
    accept_quote_and_order,
    add_quote_version,
    decline_quote,
    can_access,
    create_export_quote,
    create_export_request,
    create_wholesale_quote,
    create_wholesale_request,
    request_revision,
    serialize_proforma,
    serialize_quote,
    serialize_request,
)
from app.services.order_service import serialize_order

wholesale_router = APIRouter(prefix="/wholesale", tags=["wholesale"])
export_router = APIRouter(prefix="/export", tags=["export"])


def _req_out(item: WholesaleRequest, include_token: bool = False) -> dict:
    return serialize_request(item, include_token=include_token)


def _ex_req_out(item: ExportRequest, include_token: bool = False) -> dict:
    data = serialize_request(item, include_token=include_token)
    data["contact_name"] = item.contact_name
    return data


@wholesale_router.get("/requests")
async def my_wholesale_requests(db: DbSession, user: OptionalUser, token: str | None = None):
    stmt = select(WholesaleRequest)
    if token:
        stmt = stmt.where(WholesaleRequest.access_token == token)
    elif user and user.role != "admin":
        stmt = stmt.where((WholesaleRequest.user_id == user.id) | (WholesaleRequest.email == user.email))
    elif not user:
        return []
    rows = (await db.scalars(stmt.order_by(WholesaleRequest.created_at.desc()))).all()
    return [_req_out(row, include_token=bool(user and user.role == "admin")) for row in rows]


@wholesale_router.post("/requests")
async def submit_wholesale(payload: WholesaleRequestIn, db: DbSession, user: OptionalUser):
    item = await create_wholesale_request(db, payload, user.id if user else None)
    return _req_out(item, include_token=True)


@wholesale_router.get("/requests/{request_id}")
async def get_wholesale_request(request_id: str, db: DbSession, user: OptionalUser, token: str | None = None):
    item = await db.scalar(select(WholesaleRequest).where(WholesaleRequest.id == request_id))
    if not item:
        raise NotFoundError("Request not found")
    can_access(item, user, token)
    return _req_out(item, include_token=bool(user and user.role == "admin"))


@wholesale_router.get("/quotes")
async def my_wholesale_quotes(db: DbSession, user: OptionalUser, token: str | None = None):
    stmt = select(WholesaleQuote).options(selectinload(WholesaleQuote.versions), selectinload(WholesaleQuote.request))
    if token:
        stmt = stmt.where(WholesaleQuote.access_token == token)
    elif user and user.role != "admin":
        stmt = stmt.where(WholesaleQuote.user_id == user.id)
    elif not user:
        return []
    rows = (await db.scalars(stmt.order_by(WholesaleQuote.created_at.desc()))).all()
    return [serialize_quote(row, include_token=bool(user and user.role == "admin")) for row in rows]


@wholesale_router.get("/quotes/{quote_id}")
async def wholesale_quote_detail(quote_id: str, db: DbSession, user: OptionalUser, token: str | None = None):
    quote = await db.scalar(
        select(WholesaleQuote)
        .options(selectinload(WholesaleQuote.versions), selectinload(WholesaleQuote.request))
        .where(WholesaleQuote.id == quote_id)
    )
    if not quote:
        raise NotFoundError("Quote not found")
    can_access(quote, user, token)
    if quote.status == "sent":
        quote.status = "viewed"
        await db.commit()
    return serialize_quote(quote)


@wholesale_router.post("/quotes/{quote_id}/revision")
async def wholesale_revision(quote_id: str, payload: RevisionIn, db: DbSession, user: OptionalUser, token: str | None = None):
    quote = await db.scalar(
        select(WholesaleQuote).options(selectinload(WholesaleQuote.versions), selectinload(WholesaleQuote.request)).where(WholesaleQuote.id == quote_id)
    )
    if not quote:
        raise NotFoundError("Quote not found")
    can_access(quote, user, token)
    await request_revision(db, quote, payload.message)
    return serialize_quote(quote)


@wholesale_router.post("/quotes/{quote_id}/accept")
async def wholesale_accept(quote_id: str, db: DbSession, user: OptionalUser, token: str | None = None):
    quote = await db.scalar(
        select(WholesaleQuote).options(selectinload(WholesaleQuote.versions), selectinload(WholesaleQuote.request)).where(WholesaleQuote.id == quote_id)
    )
    if not quote:
        raise NotFoundError("Quote not found")
    can_access(quote, user, token)
    order = await accept_quote_and_order(db, quote, "wholesale")
    from sqlalchemy.orm import selectinload as _s
    from app.models import Order

    order = await db.scalar(select(Order).options(_s(Order.items), _s(Order.payments)).where(Order.id == order.id))
    return {"quote": serialize_quote(quote), "order": await serialize_order(order, include_token=True)}


@wholesale_router.post("/quotes/{quote_id}/decline")
async def wholesale_decline(quote_id: str, db: DbSession, user: OptionalUser, token: str | None = None):
    quote = await db.scalar(
        select(WholesaleQuote).options(selectinload(WholesaleQuote.versions), selectinload(WholesaleQuote.request)).where(WholesaleQuote.id == quote_id)
    )
    if not quote:
        raise NotFoundError("Quote not found")
    can_access(quote, user, token)
    await decline_quote(db, quote)
    return serialize_quote(quote)


@export_router.get("/requests")
async def my_export_requests(db: DbSession, user: OptionalUser, token: str | None = None):
    stmt = select(ExportRequest)
    if token:
        stmt = stmt.where(ExportRequest.access_token == token)
    elif user and user.role != "admin":
        stmt = stmt.where((ExportRequest.user_id == user.id) | (ExportRequest.email == user.email))
    elif not user:
        return []
    rows = (await db.scalars(stmt.order_by(ExportRequest.created_at.desc()))).all()
    return [_ex_req_out(row, include_token=bool(user and user.role == "admin")) for row in rows]


@export_router.post("/requests")
async def submit_export(payload: ExportRequestIn, db: DbSession, user: OptionalUser):
    item = await create_export_request(db, payload, user.id if user else None)
    return _ex_req_out(item, include_token=True)


@export_router.get("/requests/{request_id}")
async def get_export_request(request_id: str, db: DbSession, user: OptionalUser, token: str | None = None):
    item = await db.scalar(select(ExportRequest).where(ExportRequest.id == request_id))
    if not item:
        raise NotFoundError("Request not found")
    can_access(item, user, token)
    return _ex_req_out(item, include_token=bool(user and user.role == "admin"))


@export_router.get("/quotes")
async def my_export_quotes(db: DbSession, user: OptionalUser, token: str | None = None):
    stmt = select(ExportQuote).options(selectinload(ExportQuote.versions), selectinload(ExportQuote.request))
    if token:
        stmt = stmt.where(ExportQuote.access_token == token)
    elif user and user.role != "admin":
        stmt = stmt.where(ExportQuote.user_id == user.id)
    elif not user:
        return []
    rows = (await db.scalars(stmt.order_by(ExportQuote.created_at.desc()))).all()
    return [serialize_quote(row, include_token=bool(user and user.role == "admin")) for row in rows]


@export_router.get("/quotes/{quote_id}")
async def export_quote_detail(quote_id: str, db: DbSession, user: OptionalUser, token: str | None = None):
    quote = await db.scalar(
        select(ExportQuote).options(selectinload(ExportQuote.versions), selectinload(ExportQuote.request)).where(ExportQuote.id == quote_id)
    )
    if not quote:
        raise NotFoundError("Quote not found")
    can_access(quote, user, token)
    if quote.status == "sent":
        quote.status = "viewed"
        await db.commit()
    return serialize_quote(quote)


@export_router.post("/quotes/{quote_id}/revision")
async def export_revision(quote_id: str, payload: RevisionIn, db: DbSession, user: OptionalUser, token: str | None = None):
    quote = await db.scalar(
        select(ExportQuote).options(selectinload(ExportQuote.versions), selectinload(ExportQuote.request)).where(ExportQuote.id == quote_id)
    )
    if not quote:
        raise NotFoundError("Quote not found")
    can_access(quote, user, token)
    await request_revision(db, quote, payload.message)
    return serialize_quote(quote)


@export_router.post("/quotes/{quote_id}/accept")
async def export_accept(quote_id: str, db: DbSession, user: OptionalUser, token: str | None = None):
    quote = await db.scalar(
        select(ExportQuote).options(selectinload(ExportQuote.versions), selectinload(ExportQuote.request)).where(ExportQuote.id == quote_id)
    )
    if not quote:
        raise NotFoundError("Quote not found")
    can_access(quote, user, token)
    order = await accept_quote_and_order(db, quote, "export")
    from sqlalchemy.orm import selectinload as _s
    from app.models import Order

    order = await db.scalar(select(Order).options(_s(Order.items), _s(Order.payments)).where(Order.id == order.id))
    return {"quote": serialize_quote(quote), "order": await serialize_order(order, include_token=True)}


@export_router.post("/quotes/{quote_id}/decline")
async def export_decline(quote_id: str, db: DbSession, user: OptionalUser, token: str | None = None):
    quote = await db.scalar(
        select(ExportQuote).options(selectinload(ExportQuote.versions), selectinload(ExportQuote.request)).where(ExportQuote.id == quote_id)
    )
    if not quote:
        raise NotFoundError("Quote not found")
    can_access(quote, user, token)
    await decline_quote(db, quote)
    return serialize_quote(quote)
