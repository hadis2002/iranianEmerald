from datetime import UTC, datetime

from fastapi import APIRouter, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import selectinload

from app.deps import AdminUser, DbSession
from app.exceptions import BadRequestError, ConflictError, NotFoundError
from app.models import (
    FAQ,
    Article,
    ArticleCategory,
    AuditLog,
    EmailOutbox,
    ExportQuote,
    ExportRequest,
    HomepageSection,
    Notification,
    Order,
    Packaging,
    Page,
    PaymentTransaction,
    Price,
    PriceHistory,
    Product,
    ShippingMethod,
    SiteSetting,
    Ticket,
    TicketMessage,
    User,
    WholesaleQuote,
    WholesaleRequest,
)
from app.schemas.common import (
    PRODUCT_IMAGES,
    ArticleIn,
    CategoryIn,
    FAQIn,
    HomepageSectionIn,
    PackagingIn,
    PageIn,
    PaymentReviewIn,
    PriceCreateIn,
    ProductIn,
    ProformaCreateIn,
    QuoteCreateIn,
    RequestStatusIn,
    SettingIn,
    ShippingIn,
    StatusIn,
    TicketMessageIn,
    UserAdminIn,
)
from app.services.admin_service import dashboard_metrics
from app.services.b2b_service import (
    add_quote_version,
    create_export_quote,
    create_wholesale_quote,
    generate_proforma,
    serialize_proforma,
    serialize_quote,
    serialize_request,
    update_request_status,
)
from app.services.order_service import serialize_order
from app.services.payment_service import review_receipt
from app.services.receiving import KEY as RECEIVING_KEY
from app.services.receiving import ChangeReceiving, receiving, save_receiving
from app.services.sales import utc
from app.services.settlement import locked_order, transition
from app.services.support_service import serialize_ticket
from app.utils.helpers import dumps, loads

router = APIRouter(prefix="/admin", tags=["admin"])


def _email_outbox_dict(row: EmailOutbox) -> dict:
    return {
        "id": row.id, "event_type": row.event_type, "recipient": row.recipient,
        "language": row.language, "status": row.status, "attempt_count": row.attempt_count,
        "max_attempts": row.max_attempts,
        "last_attempt_at": row.last_attempt_at.isoformat() if row.last_attempt_at else None,
        "next_attempt_at": row.next_attempt_at.isoformat() if row.next_attempt_at else None,
        "created_at": row.created_at.isoformat(), "last_error": row.last_error,
    }


@router.get("/email-outbox")
async def email_outbox(
    db: DbSession, admin: AdminUser, status: str | None = None,
    event_type: str | None = None, q: str | None = None,
):
    stmt = select(EmailOutbox).order_by(EmailOutbox.created_at.desc()).limit(300)
    if status:
        stmt = stmt.where(EmailOutbox.status == status)
    if event_type:
        stmt = stmt.where(EmailOutbox.event_type == event_type)
    if q:
        stmt = stmt.where(EmailOutbox.recipient.ilike(f"%{q.strip()}%"))
    rows = (await db.scalars(stmt)).all()
    return {"items": [_email_outbox_dict(row) for row in rows]}


@router.post("/email-outbox/{outbox_id}/retry")
async def retry_email_outbox(outbox_id: str, db: DbSession, admin: AdminUser):
    row = await db.get(EmailOutbox, outbox_id)
    if not row:
        raise NotFoundError("Email outbox item not found")
    now = datetime.now(UTC)
    if row.status != "dead":
        raise BadRequestError("Only dead emails can be retried")
    if row.expires_at and row.expires_at.replace(tzinfo=UTC) <= now:
        raise BadRequestError("Expired email cannot be retried")
    row.status, row.next_attempt_at, row.last_error = "retrying", now, None
    row.max_attempts = max(row.max_attempts, row.attempt_count + 1)
    db.add(AuditLog(actor_id=admin.id, action="email_outbox.retry", entity_type="email_outbox", entity_id=row.id))
    await db.commit()
    return _email_outbox_dict(row)


@router.get("/dashboard")
async def dashboard(db: DbSession, admin: AdminUser):
    return await dashboard_metrics(db)


@router.get("/orders")
async def admin_orders(db: DbSession, admin: AdminUser, q: str | None = None, status: str | None = None,
                       offset: int = Query(0, ge=0), limit: int = Query(50, ge=1, le=100), oldest: bool = False):
    stmt = select(Order).options(selectinload(Order.items), selectinload(Order.payments))
    if status:
        stmt = stmt.where(Order.status == status)
    if q and q.strip():
        stmt = stmt.where(Order.order_number.icontains(q.strip(), autoescape=True))
    sort = Order.created_at.asc() if oldest else Order.created_at.desc()
    rows = (await db.scalars(stmt.order_by(sort, Order.id.asc() if oldest else Order.id.desc()).offset(offset).limit(limit))).all()
    return [await serialize_order(row, internal=True) for row in rows]


@router.post("/orders/{order_id}/status")
async def admin_order_status(order_id: str, payload: StatusIn, db: DbSession, admin: AdminUser):
    order = await locked_order(db, order_id)
    transition(order, payload)
    audit = AuditLog(actor_id=admin.id, action="order.status", entity_type="order", entity_id=order.id, after_json=dumps(payload.model_dump()))
    db.add(audit)
    await db.flush()
    from app.services.notify import emit

    await emit(
        db,
        "OrderStatusChanged",
        user_id=order.user_id,
        user_email=order.guest_email,
        user_phone=loads(order.customer_json, {}).get("phone"),
        title="Order status updated",
        body=f"{order.order_number} is now {order.status}.",
        data={"order": order.order_number, "status": order.status},
        idempotency_key=f"order-status:{audit.id}",
    )
    return await serialize_order(order, internal=True)


@router.post("/orders/{order_id}/receipt/review")
async def admin_review_receipt(order_id: str, payload: PaymentReviewIn, db: DbSession, admin: AdminUser):
    order = await review_receipt(db, order_id, payload, admin.id)
    return await serialize_order(order, internal=True)


async def _admin_list(db, model, columns, q, page, per_page, serialize, *filters):
    stmt = select(model).where(*filters)
    if term := q.strip():
        stmt = stmt.where(or_(*(column.icontains(term, autoescape=True) for column in columns)))
    ordered = stmt.order_by(model.created_at.desc(), model.id.desc())
    # Keep the original array response for existing integrations.
    if page is None:
        return [serialize(row) for row in await db.scalars(ordered)]
    total = await db.scalar(select(func.count()).select_from(stmt.subquery()))
    rows = await db.scalars(ordered.offset((page - 1) * per_page).limit(per_page))
    return {"items": [serialize(row) for row in rows], "total": total}


@router.get("/customers")
async def admin_customers(
    db: DbSession, admin: AdminUser, q: str = Query("", max_length=150),
    page: int | None = Query(None, ge=1), per_page: int = Query(12, ge=1, le=100),
):
    def serialize(u: User):
        return {"id": u.id, "email": u.email, "first_name": u.first_name, "last_name": u.last_name, "phone": u.phone, "is_active": u.is_active, "created_at": u.created_at.isoformat()}

    columns = (User.email, User.phone, User.first_name, User.last_name)
    return await _admin_list(db, User, columns, q, page, per_page, serialize, User.role == "customer")


@router.get("/products")
async def admin_products(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(Product).order_by(Product.created_at.desc()))).all()
    return [
        {
            "id": p.id,
            "slug": p.slug,
            "sku": p.sku,
            "name_i18n": loads(p.name_json, {}),
            "description_i18n": loads(p.description_json, {}),
            "story_i18n": loads(p.story_json, {}),
            "images": loads(p.images_json, []),
            "available_images": PRODUCT_IMAGES,
            "is_active": p.is_active,
        }
        for p in rows
    ]


@router.patch("/products/{slug}")
async def update_product(slug: str, payload: ProductIn, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(Product).where(Product.slug == slug))
    if not item:
        raise NotFoundError("Product not found")
    item.name_json = dumps(payload.name_json)
    item.description_json = dumps(payload.description_json)
    if payload.story_json is not None:
        item.story_json = dumps(payload.story_json)
    if payload.images is not None:
        item.images_json = dumps(payload.images)
    item.is_active = payload.is_active
    db.add(AuditLog(actor_id=admin.id, action="product.update", entity_type="product", entity_id=item.id))
    await db.commit()
    return {"slug": item.slug, "is_active": item.is_active}


@router.get("/pricing")
async def admin_pricing(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(Price).order_by(Price.effective_from.desc()))).all()
    return [
        {
            "id": p.id,
            "product_id": p.product_id,
            "amount": str(p.amount),
            "currency": p.currency,
            "channel": p.channel,
            "status": p.status,
            "effective_from": p.effective_from.isoformat() if p.effective_from else None,
            "effective_to": p.effective_to.isoformat() if p.effective_to else None,
            "is_authoritative": p.is_authoritative,
            "note": p.note,
        }
        for p in rows
    ]


@router.post("/pricing")
async def create_price(payload: PriceCreateIn, db: DbSession, admin: AdminUser):
    product = await db.scalar(select(Product).where(Product.slug == "damghan-baklava").with_for_update())
    if not product:
        raise NotFoundError("Product not found")
    if payload.amount <= 0 or payload.channel not in {"retail", "wholesale", "export"} or payload.currency not in {"IRR", "USD"} or (payload.channel == "export" and payload.currency != "USD"):
        raise BadRequestError("Invalid price")
    now = datetime.now(UTC)
    start = payload.effective_from or now
    if not start.tzinfo or (payload.effective_to and not payload.effective_to.tzinfo):
        raise BadRequestError("Price dates require a timezone")
    if payload.effective_to and payload.effective_to <= max(start, now):
        raise BadRequestError("Invalid price range")
    if payload.currency == "IRR" and payload.amount != payload.amount.to_integral_value():
        raise BadRequestError("Use whole rials")
    # Keep the current price available until the scheduled replacement actually starts.
    same_market = select(Price).where(
        Price.product_id == product.id, Price.status.in_(["active", "scheduled"]),
        Price.channel == payload.channel, Price.currency == payload.currency,
    )
    for item in await db.scalars(same_market):
        previous_start = utc(item.effective_from)
        if previous_start == start:
            raise ConflictError("Duplicate price start time")
        if start <= now and previous_start < start:
            if not item.effective_to or utc(item.effective_to) > start:
                item.effective_to = start
            item.status = "archived"
    price = Price(
        product_id=product.id,
        amount=payload.amount,
        currency=payload.currency,
        channel=payload.channel,
        effective_from=start,
        effective_to=payload.effective_to,
        status="scheduled" if start > now else "active",
        note=payload.note,
        is_authoritative=True,
    )
    db.add(price)
    await db.flush()
    db.add(AuditLog(actor_id=admin.id, action="price.create", entity_type="price", entity_id=price.id,
                    after_json=payload.model_dump_json()))
    db.add(
        PriceHistory(
            product_id=product.id,
            amount=payload.amount,
            currency=payload.currency,
            channel=payload.channel,
            effective_from=price.effective_from,
            changed_by=admin.id,
            note=payload.note,
        )
    )
    await db.commit()
    await db.refresh(price)
    return {"id": price.id, "amount": str(price.amount), "status": price.status}


@router.get("/price-history")
async def price_history(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(PriceHistory).order_by(PriceHistory.created_at.desc()))).all()
    return [
        {
            "id": p.id,
            "amount": str(p.amount),
            "currency": p.currency,
            "channel": p.channel,
            "effective_from": p.effective_from.isoformat() if p.effective_from else None,
            "note": p.note,
        }
        for p in rows
    ]


@router.get("/packaging")
async def admin_packaging(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(Packaging).order_by(Packaging.sort_order))).all()
    return [
        {
            "id": p.id,
            "code": p.code,
            "title_i18n": loads(p.title_json, {}),
            "image": p.image,
            "description_i18n": loads(p.description_json, {}),
            "material_i18n": loads(p.material_json, {}),
            "min_weight_g": p.min_weight_g,
            "max_weight_g": p.max_weight_g,
            "min_qty": p.min_qty,
            "max_qty": p.max_qty,
            "allowed_channels": loads(p.allowed_channels_json, []),
            "details": loads(p.details_json, {}),
            "extra_price": str(p.extra_price),
            "is_active": p.is_active,
        }
        for p in rows
    ]


@router.patch("/packaging/{pack_id}")
async def update_packaging(pack_id: str, payload: PackagingIn, db: DbSession, admin: AdminUser):
    pack = await db.scalar(select(Packaging).where(Packaging.id == pack_id))
    if not pack:
        raise NotFoundError("Packaging not found")
    if payload.details:
        pack.details_json = payload.details.model_dump_json()
    if "image" in payload.model_fields_set:
        pack.image = payload.image
    pack.title_json = dumps(payload.title_json)
    pack.description_json = dumps(payload.description_json)
    pack.material_json = dumps(payload.material_json)
    pack.min_weight_g = payload.min_weight_g
    pack.max_weight_g = payload.max_weight_g
    pack.min_qty = payload.min_qty
    pack.max_qty = payload.max_qty
    pack.allowed_channels_json = dumps(payload.allowed_channels)
    pack.extra_price = payload.extra_price
    pack.is_active = payload.is_active
    db.add(AuditLog(actor_id=admin.id, action="packaging.update", entity_type="packaging", entity_id=pack.id,
                    after_json=payload.model_dump_json()))
    await db.commit()
    return {"id": pack.id, "code": pack.code}


@router.post("/packaging")
async def create_packaging(payload: PackagingIn, db: DbSession, admin: AdminUser):
    code = (payload.code or "").strip().lower().replace(" ", "-")
    if not code:
        raise BadRequestError("Packaging code is required")
    existing = await db.scalar(select(Packaging).where(Packaging.code == code))
    if existing:
        raise ConflictError("Packaging code already exists")
    pack = Packaging(
        image=payload.image,
        details_json=payload.details.model_dump_json() if payload.details else None,
        code=code,
        title_json=dumps(payload.title_json),
        description_json=dumps(payload.description_json),
        material_json=dumps(payload.material_json),
        min_weight_g=payload.min_weight_g,
        max_weight_g=payload.max_weight_g,
        min_qty=payload.min_qty,
        max_qty=payload.max_qty,
        allowed_channels_json=dumps(payload.allowed_channels),
        extra_price=payload.extra_price,
        is_active=payload.is_active,
    )
    db.add(pack)
    await db.flush()
    db.add(AuditLog(actor_id=admin.id, action="packaging.create", entity_type="packaging", entity_id=pack.id))
    await db.commit()
    await db.refresh(pack)
    return {"id": pack.id, "code": pack.code}


@router.get("/shipping")
async def admin_shipping(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(ShippingMethod))).all()
    return [
        {
            "id": s.id,
            "code": s.code,
            "title_i18n": loads(s.title_json, {}),
            "description_i18n": loads(s.description_json, {}),
            "channel": s.channel,
            "base_cost": str(s.base_cost),
            "per_kg_cost": str(s.per_kg_cost),
            "currency": s.currency,
            "countries": loads(s.countries_json, []),
            "min_days": s.min_days,
            "max_days": s.max_days,
            "is_active": s.is_active,
        }
        for s in rows
    ]


@router.patch("/shipping/{ship_id}")
async def update_shipping(ship_id: str, payload: ShippingIn, db: DbSession, admin: AdminUser):
    method = await db.scalar(select(ShippingMethod).where(ShippingMethod.id == ship_id))
    if not method:
        raise NotFoundError("Shipping not found")
    method.title_json = dumps(payload.title_json)
    method.description_json = dumps(payload.description_json)
    method.channel = payload.channel
    method.base_cost = payload.base_cost
    method.per_kg_cost = payload.per_kg_cost
    method.currency = payload.currency
    method.countries_json = dumps(payload.countries)
    method.min_days = payload.min_days
    method.max_days = payload.max_days
    method.is_active = payload.is_active
    db.add(AuditLog(actor_id=admin.id, action="shipping.update", entity_type="shipping", entity_id=method.id,
                    after_json=dumps(payload.model_dump(mode="json"))))
    await db.commit()
    return {"id": method.id}


@router.post("/shipping")
async def create_shipping(payload: ShippingIn, db: DbSession, admin: AdminUser):
    code = (payload.code or "").strip().lower().replace(" ", "-")
    if not code:
        raise BadRequestError("Shipping code is required")
    existing = await db.scalar(select(ShippingMethod).where(ShippingMethod.code == code))
    if existing:
        raise ConflictError("Shipping code already exists")
    method = ShippingMethod(
        code=code,
        title_json=dumps(payload.title_json),
        description_json=dumps(payload.description_json),
        channel=payload.channel,
        base_cost=payload.base_cost,
        per_kg_cost=payload.per_kg_cost,
        currency=payload.currency,
        countries_json=dumps(payload.countries),
        min_days=payload.min_days,
        max_days=payload.max_days,
        is_active=payload.is_active,
    )
    db.add(method)
    await db.flush()
    db.add(AuditLog(actor_id=admin.id, action="shipping.create", entity_type="shipping", entity_id=method.id))
    await db.commit()
    await db.refresh(method)
    return {"id": method.id, "code": method.code}


@router.get("/wholesale/requests")
async def admin_ws_requests(
    db: DbSession, admin: AdminUser, q: str = Query("", max_length=150),
    page: int | None = Query(None, ge=1), per_page: int = Query(12, ge=1, le=100),
):
    columns = (WholesaleRequest.request_number, WholesaleRequest.name, WholesaleRequest.city, WholesaleRequest.company, WholesaleRequest.country, WholesaleRequest.email, WholesaleRequest.status)
    return await _admin_list(db, WholesaleRequest, columns, q, page, per_page, serialize_request)


@router.post("/wholesale/requests/{request_id}/status")
async def admin_ws_status(request_id: str, payload: RequestStatusIn, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(WholesaleRequest).where(WholesaleRequest.id == request_id))
    if not item:
        raise NotFoundError("Wholesale request not found")
    return serialize_request(await update_request_status(db, item, payload), include_token=True)


@router.post("/wholesale/requests/{request_id}/proforma")
async def admin_ws_proforma(request_id: str, payload: ProformaCreateIn, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(WholesaleRequest).where(WholesaleRequest.id == request_id))
    if not item:
        raise NotFoundError("Wholesale request not found")
    invoice = await generate_proforma(db, item, payload, admin.id, "wholesale")
    return serialize_proforma(invoice)


@router.post("/wholesale/requests/{request_id}/quotes")
async def admin_ws_quote(request_id: str, payload: QuoteCreateIn, db: DbSession, admin: AdminUser):
    quote = await create_wholesale_quote(db, request_id, payload, admin.id)
    quote = await db.scalar(select(WholesaleQuote).options(selectinload(WholesaleQuote.versions), selectinload(WholesaleQuote.request)).where(WholesaleQuote.id == quote.id))
    return serialize_quote(quote, include_token=True)


@router.post("/wholesale/quotes/{quote_id}/versions")
async def admin_ws_version(quote_id: str, payload: QuoteCreateIn, db: DbSession, admin: AdminUser):
    quote = await db.scalar(select(WholesaleQuote).options(selectinload(WholesaleQuote.versions), selectinload(WholesaleQuote.request)).where(WholesaleQuote.id == quote_id))
    if not quote:
        raise NotFoundError("Quote not found")
    await add_quote_version(db, quote, payload, admin.id)
    db.expunge_all()
    quote = await db.scalar(
        select(WholesaleQuote)
        .options(selectinload(WholesaleQuote.versions), selectinload(WholesaleQuote.request))
        .where(WholesaleQuote.id == quote_id)
    )
    return serialize_quote(quote, include_token=True)


@router.get("/wholesale/quotes")
async def admin_ws_quotes(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(WholesaleQuote).options(selectinload(WholesaleQuote.versions), selectinload(WholesaleQuote.request)).order_by(WholesaleQuote.created_at.desc()))).all()
    return [serialize_quote(row, include_token=True) for row in rows]


@router.get("/export/requests")
async def admin_ex_requests(
    db: DbSession, admin: AdminUser, q: str = Query("", max_length=150),
    page: int | None = Query(None, ge=1), per_page: int = Query(12, ge=1, le=100),
):
    columns = (ExportRequest.request_number, ExportRequest.contact_name, ExportRequest.city, ExportRequest.company, ExportRequest.country, ExportRequest.email, ExportRequest.status)
    return await _admin_list(db, ExportRequest, columns, q, page, per_page, serialize_request)


@router.post("/export/requests/{request_id}/status")
async def admin_ex_status(request_id: str, payload: RequestStatusIn, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(ExportRequest).where(ExportRequest.id == request_id))
    if not item:
        raise NotFoundError("Export request not found")
    return serialize_request(await update_request_status(db, item, payload), include_token=True)


@router.post("/export/requests/{request_id}/proforma")
async def admin_ex_proforma(request_id: str, payload: ProformaCreateIn, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(ExportRequest).where(ExportRequest.id == request_id))
    if not item:
        raise NotFoundError("Export request not found")
    invoice = await generate_proforma(db, item, payload, admin.id, "export")
    return serialize_proforma(invoice)


@router.post("/export/requests/{request_id}/quotes")
async def admin_ex_quote(request_id: str, payload: QuoteCreateIn, db: DbSession, admin: AdminUser):
    quote = await create_export_quote(db, request_id, payload, admin.id)
    quote = await db.scalar(select(ExportQuote).options(selectinload(ExportQuote.versions), selectinload(ExportQuote.request)).where(ExportQuote.id == quote.id))
    return serialize_quote(quote, include_token=True)


@router.post("/export/quotes/{quote_id}/versions")
async def admin_ex_version(quote_id: str, payload: QuoteCreateIn, db: DbSession, admin: AdminUser):
    quote = await db.scalar(select(ExportQuote).options(selectinload(ExportQuote.versions), selectinload(ExportQuote.request)).where(ExportQuote.id == quote_id))
    if not quote:
        raise NotFoundError("Quote not found")
    await add_quote_version(db, quote, payload, admin.id)
    db.expunge_all()
    quote = await db.scalar(
        select(ExportQuote)
        .options(selectinload(ExportQuote.versions), selectinload(ExportQuote.request))
        .where(ExportQuote.id == quote_id)
    )
    return serialize_quote(quote, include_token=True)


@router.get("/export/quotes")
async def admin_ex_quotes(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(ExportQuote).options(selectinload(ExportQuote.versions), selectinload(ExportQuote.request)).order_by(ExportQuote.created_at.desc()))).all()
    return [serialize_quote(row, include_token=True) for row in rows]


@router.get("/tickets")
async def admin_tickets(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(Ticket).options(selectinload(Ticket.messages)).order_by(Ticket.created_at.desc()))).all()
    return [serialize_ticket(row) for row in rows]


@router.post("/tickets/{ticket_id}/messages")
async def admin_ticket_reply(ticket_id: str, payload: TicketMessageIn, db: DbSession, admin: AdminUser):
    ticket = await db.scalar(select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket_id))
    if not ticket:
        raise NotFoundError("Ticket not found")
    attachments = dumps({"sticker": payload.sticker}) if payload.sticker else "[]"
    db.add(TicketMessage(ticket_id=ticket.id, author_id=admin.id, is_admin=True, body=payload.body or payload.sticker or "", attachments_json=attachments))
    ticket.status = "waiting_for_customer"
    await db.commit()
    db.expunge_all()
    ticket = await db.scalar(select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket_id))
    data = serialize_ticket(ticket)
    from app.services.notify import emit
    from app.ws.hub import hub

    await hub.broadcast(ticket.id, {"type": "message", "ticket": data})
    await emit(db, "TicketReplyCreated", user_id=ticket.user_id, user_email=ticket.guest_email, title="New reply on your ticket", body=ticket.ticket_number, data={"ticket_id": ticket.id})
    return data


@router.post("/tickets/{ticket_id}/status")
async def admin_ticket_status(ticket_id: str, payload: StatusIn, db: DbSession, admin: AdminUser):
    ticket = await db.scalar(select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket_id))
    if not ticket:
        raise NotFoundError("Ticket not found")
    if payload.status not in {"open","in_progress","waiting_for_customer","resolved","declined","closed"}:
        raise BadRequestError("Invalid ticket status")
    ticket.status = payload.status
    db.add(AuditLog(actor_id=admin.id, entity_type="ticket", entity_id=ticket.id,
                    action="ticket.status", after_json=dumps({"status": ticket.status})))
    await db.commit()
    return serialize_ticket(ticket)


@router.get("/faq")
async def admin_faq(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(FAQ).order_by(FAQ.sort_order))).all()
    return [{"id": f.id, "category": f.category, "question_i18n": loads(f.question_json, {}), "answer_i18n": loads(f.answer_json, {}), "keywords": loads(f.keywords_json, []), "sort_order": f.sort_order, "is_active": f.is_active} for f in rows]


@router.post("/faq")
async def create_faq(payload: FAQIn, db: DbSession, admin: AdminUser):
    item = FAQ(category=payload.category, question_json=dumps(payload.question_json), answer_json=dumps(payload.answer_json), keywords_json=dumps(payload.keywords), sort_order=payload.sort_order, is_active=payload.is_active)
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return {"id": item.id}


@router.patch("/faq/{faq_id}")
async def update_faq(faq_id: str, payload: FAQIn, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(FAQ).where(FAQ.id == faq_id))
    if not item:
        raise NotFoundError("FAQ not found")
    item.category = payload.category
    item.question_json = dumps(payload.question_json)
    item.answer_json = dumps(payload.answer_json)
    item.keywords_json = dumps(payload.keywords)
    item.sort_order = payload.sort_order
    item.is_active = payload.is_active
    await db.commit()
    return {"id": item.id}


@router.get("/articles")
async def admin_articles(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(Article))).all()
    return [{"id": a.id, "slug": a.slug, "title_i18n": loads(a.title_json, {}), "excerpt_i18n": loads(a.excerpt_json, {}), "body_i18n": loads(a.body_json, {}), "cover_image": a.cover_image, "category_id": a.category_id, "is_published": a.is_published} for a in rows]


@router.post("/articles")
async def create_article(payload: ArticleIn, db: DbSession, admin: AdminUser):
    item = Article(slug=payload.slug, title_json=dumps(payload.title_json), excerpt_json=dumps(payload.excerpt_json), body_json=dumps(payload.body_json), cover_image=payload.cover_image, category_id=payload.category_id, is_published=payload.is_published, published_at=datetime.now(UTC) if payload.is_published else None)
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return {"id": item.id, "slug": item.slug}


@router.patch("/articles/{article_id}")
async def update_article(article_id: str, payload: ArticleIn, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(Article).where(Article.id == article_id))
    if not item:
        raise NotFoundError("Article not found")
    item.slug = payload.slug
    item.title_json = dumps(payload.title_json)
    item.excerpt_json = dumps(payload.excerpt_json)
    item.body_json = dumps(payload.body_json)
    item.cover_image = payload.cover_image
    item.is_published = payload.is_published
    await db.commit()
    return {"id": item.id}


@router.get("/pages")
async def admin_pages(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(Page))).all()
    return [{"id": p.id, "slug": p.slug, "title_i18n": loads(p.title_json, {}), "body_i18n": loads(p.body_json, {})} for p in rows]


@router.patch("/pages/{slug}")
async def update_page(slug: str, payload: PageIn, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(Page).where(Page.slug == slug))
    if not item:
        raise NotFoundError("Page not found")
    item.title_json = dumps(payload.title_json)
    item.body_json = dumps(payload.body_json)
    item.seo_json = dumps(payload.seo_json)
    item.is_published = payload.is_published
    await db.commit()
    return {"slug": item.slug}


@router.get("/homepage")
async def admin_homepage(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(HomepageSection).order_by(HomepageSection.sort_order))).all()
    return [{"id": s.id, "key": s.key, "content": loads(s.content_json, {}), "images": loads(s.images_json, []), "is_visible": s.is_visible} for s in rows]


@router.patch("/homepage/{key}")
async def update_homepage(key: str, payload: HomepageSectionIn, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(HomepageSection).where(HomepageSection.key == key))
    if not item:
        raise NotFoundError("Section not found")
    item.content_json = dumps(payload.content_json)
    item.images_json = dumps(payload.images_json)
    item.is_visible = payload.is_visible
    await db.commit()
    return {"key": item.key}


@router.get("/audit-logs")
async def audit_logs(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(200))).all()
    return [{"id": a.id, "action": a.action, "entity_type": a.entity_type, "entity_id": a.entity_id, "created_at": a.created_at.isoformat()} for a in rows]


@router.get("/users")
async def admin_users(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(User))).all()
    return [{"id": u.id, "email": u.email, "first_name": u.first_name, "last_name": u.last_name, "role": u.role, "is_active": u.is_active} for u in rows]


@router.patch("/users/{user_id}")
async def update_user(user_id: str, payload: UserAdminIn, db: DbSession, admin: AdminUser):
    user = await db.scalar(select(User).where(User.id == user_id))
    if not user:
        raise NotFoundError("User not found")
    if user.id == admin.id and (payload.is_active is False or payload.role == "customer"):
        raise BadRequestError("Cannot deactivate your own account")
    if payload.role is not None:
        if payload.role not in {"customer", "admin"}:
            raise BadRequestError("Unknown role")
        user.role = payload.role
    if payload.is_active is not None:
        user.is_active = payload.is_active
    db.add(AuditLog(actor_id=admin.id, action="user.update", entity_type="user", entity_id=user.id, after_json=dumps(payload.model_dump())))
    await db.commit()
    return {"id": user.id, "email": user.email, "role": user.role, "is_active": user.is_active}


@router.get("/payments")
async def admin_payments(
    db: DbSession, admin: AdminUser, q: str = Query("", max_length=150),
    page: int | None = Query(None, ge=1), per_page: int = Query(12, ge=1, le=100),
):
    def serialize(p: PaymentTransaction):
        return {
            "id": p.id,
            "order_id": p.order_id,
            "provider": p.provider,
            "status": p.status,
            "amount": str(p.amount),
            "currency": p.currency,
            "track_id": p.track_id,
            "ref_number": p.ref_number,
            "has_receipt": bool(p.receipt_path),
            "created_at": p.created_at.isoformat() if p.created_at else None,
        }

    columns = (PaymentTransaction.order_id, PaymentTransaction.track_id, PaymentTransaction.ref_number, PaymentTransaction.provider, PaymentTransaction.currency, PaymentTransaction.status)
    return await _admin_list(db, PaymentTransaction, columns, q, page, per_page, serialize)


@router.get("/notifications")
async def admin_notifications(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(Notification).order_by(Notification.created_at.desc()).limit(200))).all()
    return [
        {
            "id": n.id,
            "type": n.type,
            "title": n.title,
            "body": n.body,
            "data": loads(n.data_json, {}),
            "is_read": n.is_read,
            "created_at": n.created_at.isoformat() if n.created_at else None,
        }
        for n in rows
    ]


@router.post("/notifications/{note_id}/read")
async def mark_notification_read(note_id: str, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(Notification).where(Notification.id == note_id))
    if not item:
        raise NotFoundError("Notification not found")
    item.is_read = True
    await db.commit()
    return {"id": item.id, "is_read": True}


@router.post("/notifications/read-all")
async def mark_all_notifications_read(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(Notification).where(Notification.is_read.is_(False)))).all()
    for item in rows:
        item.is_read = True
    await db.commit()
    return {"ok": True, "updated": len(rows)}


@router.get("/categories")
async def admin_categories(db: DbSession, admin: AdminUser):
    rows = (await db.scalars(select(ArticleCategory))).all()
    return [{"id": c.id, "slug": c.slug, "title_i18n": loads(c.title_json, {})} for c in rows]


@router.post("/categories")
async def create_category(payload: CategoryIn, db: DbSession, admin: AdminUser):
    item = ArticleCategory(slug=payload.slug, title_json=dumps(payload.title_json))
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return {"id": item.id, "slug": item.slug}


@router.patch("/categories/{cat_id}")
async def update_category(cat_id: str, payload: CategoryIn, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(ArticleCategory).where(ArticleCategory.id == cat_id))
    if not item:
        raise NotFoundError("Category not found")
    item.slug = payload.slug
    item.title_json = dumps(payload.title_json)
    await db.commit()
    return {"id": item.id, "slug": item.slug}


@router.delete("/categories/{cat_id}")
async def delete_category(cat_id: str, db: DbSession, admin: AdminUser):
    item = await db.scalar(select(ArticleCategory).where(ArticleCategory.id == cat_id))
    if not item:
        raise NotFoundError("Category not found")
    in_use = await db.scalar(select(Article.id).where(Article.category_id == cat_id).limit(1))
    if in_use:
        raise ConflictError("Category has articles")
    await db.delete(item)
    db.add(AuditLog(actor_id=admin.id, action="category.delete", entity_type="category", entity_id=cat_id))
    await db.commit()
    return {"ok": True}


@router.get("/settings")
async def admin_settings(db: DbSession, admin: AdminUser):
    from app.config import settings as app_settings

    rows = (await db.scalars(select(SiteSetting).where(SiteSetting.key != RECEIVING_KEY))).all()
    config = await receiving(db)
    return {
        "telegram_configured": bool(app_settings.telegram_bot_token and app_settings.telegram_admin_chat_id),
        "telegram_enabled": app_settings.telegram_enabled,
        "zibal_mock": app_settings.zibal_mock,
        "crypto_enabled": bool(config.crypto_enabled and config.address),
        "email_enabled": app_settings.email_enabled,
        "email_ready": app_settings.email_ready,
        "email_provider": app_settings.resolved_email_provider,
        "frontend_url": app_settings.frontend_url,
        "cms": [{"key": s.key, "value": loads(s.value_json, {})} for s in rows],
    }


@router.get("/receiving")
async def receiving_details(db: DbSession, admin: AdminUser):
    return await receiving(db)


@router.put("/receiving")
async def change_receiving(payload: ChangeReceiving, db: DbSession, admin: AdminUser):
    return await save_receiving(db, payload.data, admin.id)


@router.patch("/settings/{key}")
async def update_setting(key: str, payload: SettingIn, db: DbSession, admin: AdminUser):
    if key == RECEIVING_KEY:
        raise BadRequestError("Use the receiving settings form")
    data = payload.model_dump(exclude_unset=True)
    item = await db.scalar(select(SiteSetting).where(SiteSetting.key == key))
    if not item:
        item = SiteSetting(key=key, value_json=dumps(data))
        db.add(item)
    else:
        item.value_json = dumps(data)
    await db.commit()
    return {"key": key}
