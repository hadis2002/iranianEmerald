from datetime import datetime, timezone

UTC = timezone.utc
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from datetime import timedelta

from app.exceptions import BadRequestError, ForbiddenError, NotFoundError
from app.models import (
    ExportQuote,
    ExportQuoteVersion,
    ExportRequest,
    Order,
    OrderItem,
    OrderStatus,
    ProformaInvoice,
    QuoteStatus,
    RequestStatus,
    WholesaleQuote,
    WholesaleQuoteVersion,
    WholesaleRequest,
)
from app.schemas.common import ExportRequestIn, ProformaCreateIn, QuoteCreateIn, RequestStatusIn, WholesaleRequestIn
from app.services.notify import emit
from app.services.pricing_service import current_retail_price, get_packaging, get_product, validate_item_rules
from app.utils.helpers import dumps, generate_number, money, price_for_weight, random_token


def _quote_total(unit_price: Decimal, weight_g: int, quantity: int, discount: Decimal, shipping: Decimal, extra: Decimal) -> Decimal:
    line = price_for_weight(money(unit_price), weight_g, quantity)
    return money(line - money(discount) + money(shipping) + money(extra))


def _measure_for_pack(payload, pack) -> tuple[int, int, str]:
    basis = getattr(payload, "order_basis", "weight") or "weight"
    weight_g = int(payload.weight_g or 0)
    quantity = int(payload.quantity or 1)
    if basis == "quantity":
        if weight_g <= 0:
            weight_g = pack.min_weight_g
        validate_item_rules(pack, weight_g, quantity, basis="quantity")
    else:
        validate_item_rules(pack, weight_g, quantity, basis="weight")
    return weight_g, quantity, basis


async def create_wholesale_request(db: AsyncSession, payload: WholesaleRequestIn, user_id: str | None) -> WholesaleRequest:
    product = await get_product(db, payload.product_slug)
    pack = await get_packaging(db, payload.packaging_code, "wholesale")
    weight_g, quantity, basis = _measure_for_pack(payload, pack)
    request = WholesaleRequest(
        request_number=generate_number("WS"),
        user_id=user_id,
        access_token=random_token(24),
        name=payload.name,
        company=payload.company,
        email=str(payload.email).lower(),
        phone=payload.phone,
        country=payload.country,
        province=payload.province,
        city=payload.city,
        address_line=payload.address_line,
        buyer_type=payload.buyer_type,
        product_id=product.id,
        packaging_id=pack.id,
        order_basis=basis,
        weight_g=weight_g,
        quantity=quantity,
        destination=payload.destination,
        delivery_requirements=payload.delivery_requirements,
        desired_delivery_date=payload.desired_delivery_date,
        notes=payload.notes,
        status=RequestStatus.SUBMITTED.value,
    )
    db.add(request)
    await db.flush()
    await db.refresh(request)
    await emit(
        db,
        "WholesaleRequestCreated",
        user_id=user_id,
        user_email=request.email,
        title="Wholesale request received",
        body=f"Request {request.request_number} was submitted and is awaiting review.",
        notify_admins=True,
        data={"request_id": request.id, "number": request.request_number},
    )
    return request


async def create_export_request(db: AsyncSession, payload: ExportRequestIn, user_id: str | None) -> ExportRequest:
    product = await get_product(db, payload.product_slug)
    pack = await get_packaging(db, payload.packaging_code, "export")
    weight_g, quantity, basis = _measure_for_pack(payload, pack)
    request = ExportRequest(
        request_number=generate_number("EX"),
        user_id=user_id,
        access_token=random_token(24),
        contact_name=payload.contact_name,
        company=payload.company,
        email=str(payload.email).lower(),
        phone=payload.phone,
        country=payload.country,
        province=payload.province,
        city=payload.city,
        address_line=payload.address_line,
        product_id=product.id,
        packaging_id=pack.id,
        order_basis=basis,
        weight_g=weight_g,
        quantity=quantity,
        currency=payload.currency,
        destination=payload.destination,
        shipping_requirements=payload.shipping_requirements,
        desired_delivery_date=payload.desired_delivery_date,
        additional_requirements=payload.additional_requirements,
        status=RequestStatus.SUBMITTED.value,
    )
    db.add(request)
    await db.flush()
    await db.refresh(request)
    await emit(
        db,
        "ExportRequestCreated",
        user_id=user_id,
        user_email=request.email,
        title="Export request received",
        body=f"Request {request.request_number} was submitted and is awaiting review.",
        notify_admins=True,
        data={"request_id": request.id, "number": request.request_number},
    )
    return request


async def create_wholesale_quote(db: AsyncSession, request_id: str, payload: QuoteCreateIn, admin_id: str) -> WholesaleQuote:
    request = await db.scalar(select(WholesaleRequest).where(WholesaleRequest.id == request_id))
    if not request:
        raise NotFoundError("Wholesale request not found")
    total = _quote_total(payload.unit_price, request.weight_g, request.quantity, payload.discount, payload.shipping, payload.additional_costs)
    quote = WholesaleQuote(
        quote_number=generate_number("WQ"),
        request_id=request.id,
        user_id=request.user_id,
        access_token=random_token(24),
        current_version=1,
        status=QuoteStatus.SENT.value,
        currency=payload.currency,
    )
    db.add(quote)
    await db.flush()
    db.add(
        WholesaleQuoteVersion(
            quote_id=quote.id,
            version=1,
            unit_price=money(payload.unit_price),
            discount=money(payload.discount),
            shipping=money(payload.shipping),
            additional_costs=money(payload.additional_costs),
            total=total,
            expiry=payload.expiry,
            notes=payload.notes,
            terms=payload.terms,
            created_by=admin_id,
        )
    )
    request.status = RequestStatus.AWAITING_CUSTOMER.value
    await db.flush()
    await db.refresh(quote)
    await emit(
        db,
        "WholesaleQuoted",
        user_id=request.user_id,
        user_email=request.email,
        title="Wholesale quotation ready",
        body=f"Quotation {quote.quote_number} is ready for request {request.request_number}.",
        notify_admins=False,
        data={"quote": quote.quote_number, "request": request.request_number},
    )
    return quote


async def create_export_quote(db: AsyncSession, request_id: str, payload: QuoteCreateIn, admin_id: str) -> ExportQuote:
    request = await db.scalar(select(ExportRequest).where(ExportRequest.id == request_id))
    if not request:
        raise NotFoundError("Export request not found")
    total = _quote_total(payload.unit_price, request.weight_g, request.quantity, payload.discount, payload.shipping, payload.additional_costs)
    quote = ExportQuote(
        quote_number=generate_number("EQ"),
        request_id=request.id,
        user_id=request.user_id,
        access_token=random_token(24),
        current_version=1,
        status=QuoteStatus.SENT.value,
        currency=payload.currency,
    )
    db.add(quote)
    await db.flush()
    db.add(
        ExportQuoteVersion(
            quote_id=quote.id,
            version=1,
            unit_price=money(payload.unit_price),
            discount=money(payload.discount),
            shipping=money(payload.shipping),
            additional_costs=money(payload.additional_costs),
            total=total,
            expiry=payload.expiry,
            notes=payload.notes,
            terms=payload.terms,
            created_by=admin_id,
        )
    )
    request.status = RequestStatus.AWAITING_CUSTOMER.value
    await db.flush()
    await db.refresh(quote)
    await emit(
        db,
        "ExportQuoted",
        user_id=request.user_id,
        user_email=request.email,
        title="Export quotation ready",
        body=f"Quotation {quote.quote_number} is ready for request {request.request_number}.",
        data={"quote": quote.quote_number, "request": request.request_number},
    )
    return quote


async def add_quote_version(db: AsyncSession, quote: WholesaleQuote | ExportQuote, payload: QuoteCreateIn, admin_id: str, request_weight: int, request_qty: int) -> None:
    if quote.status in {QuoteStatus.ACCEPTED.value, QuoteStatus.CANCELLED.value, QuoteStatus.EXPIRED.value}:
        raise BadRequestError("This quote can no longer be revised")
    next_version = quote.current_version + 1
    total = _quote_total(payload.unit_price, request_weight, request_qty, payload.discount, payload.shipping, payload.additional_costs)
    model = WholesaleQuoteVersion if isinstance(quote, WholesaleQuote) else ExportQuoteVersion
    db.add(
        model(
            quote_id=quote.id,
            version=next_version,
            unit_price=money(payload.unit_price),
            discount=money(payload.discount),
            shipping=money(payload.shipping),
            additional_costs=money(payload.additional_costs),
            total=total,
            expiry=payload.expiry,
            notes=payload.notes,
            terms=payload.terms,
            created_by=admin_id,
        )
    )
    quote.current_version = next_version
    quote.status = QuoteStatus.SENT.value
    quote.currency = payload.currency
    number = quote.quote_number
    await emit(
        db,
        "ProformaInvoiceCreated",
        user_id=quote.user_id,
        title="Updated quotation",
        body=f"Quote {number} was revised to version {next_version}.",
        data={"quote": number, "version": next_version},
    )


async def request_revision(db: AsyncSession, quote: WholesaleQuote | ExportQuote, message: str) -> None:
    _ensure_open(quote)
    quote.status = QuoteStatus.REVISION_REQUESTED.value
    await emit(
        db,
        "WholesaleRequestStatusChanged" if isinstance(quote, WholesaleQuote) else "ExportRequestStatusChanged",
        user_id=quote.user_id,
        title="Revision requested",
        body=message,
        notify_admins=True,
        data={"quote": quote.quote_number, "version": quote.current_version, "status": quote.status},
        idempotency_key=f"quote-revision:{quote.id}:{quote.current_version or 0}",
    )


async def accept_quote_and_order(db: AsyncSession, quote: WholesaleQuote | ExportQuote, kind: str) -> Order:
    _ensure_open(quote)
    version = _current_version(quote)
    if version.expiry and version.expiry.replace(tzinfo=UTC) < datetime.now(UTC):
        quote.status = QuoteStatus.EXPIRED.value
        await db.commit()
        raise BadRequestError("This quote has expired")
    request = quote.request
    quote.status = QuoteStatus.ACCEPTED.value
    request.status = RequestStatus.CONVERTED.value
    channel = "wholesale" if kind == "wholesale" else "export"
    order = Order(
        order_number=generate_number("DMG"),
        tracking_token=random_token(24),
        user_id=quote.user_id,
        channel=channel,
        status=OrderStatus.PENDING_CONFIRMATION.value,
        guest_email=request.email,
        customer_json=dumps(
            {
                "name": getattr(request, "name", None) or getattr(request, "contact_name", ""),
                "company": request.company,
                "email": request.email,
                "phone": request.phone,
            }
        ),
        address_json=dumps({"country": request.country, "city": request.city, "line1": request.destination, "phone": request.phone, "full_name": request.company}),
        subtotal=money(version.total) - money(version.shipping),
        shipping_cost=version.shipping,
        discount=version.discount,
        total=version.total,
        currency=quote.currency,
        quote_id=quote.id,
        notes=version.notes,
    )
    db.add(order)
    await db.flush()
    db.add(
        OrderItem(
            order_id=order.id,
            product_id=request.product_id,
            packaging_id=request.packaging_id,
            weight_g=request.weight_g,
            quantity=request.quantity,
            unit_price_per_kg=version.unit_price,
            packaging_extra=Decimal("0"),
            line_total=version.total,
            product_snapshot_json=dumps({"channel": channel, "quote": quote.quote_number, "version": version.version}),
        )
    )
    request.converted_order_id = order.id
    request.status = RequestStatus.INVOICED.value
    await _create_final_invoice(db, request, version, order, kind)
    await db.flush()
    await db.refresh(order)
    await emit(
        db,
        "OrderCreated",
        user_id=quote.user_id,
        user_email=request.email,
        title="Order created from quotation",
        body=f"Order {order.order_number} was created from {quote.quote_number}.",
        notify_admins=True,
        data={"order": order.order_number, "quote": quote.quote_number},
    )
    return order


async def decline_quote(db: AsyncSession, quote: WholesaleQuote | ExportQuote) -> WholesaleQuote | ExportQuote:
    _ensure_open(quote)
    quote.status = QuoteStatus.REJECTED.value
    if quote.request:
        quote.request.status = RequestStatus.CUSTOMER_DECLINED.value
    await db.commit()
    await db.refresh(quote)
    return quote


async def _create_final_invoice(db: AsyncSession, request, version, order: Order, kind: str) -> ProformaInvoice:
    year = datetime.now(UTC).year
    count = len((await db.scalars(select(ProformaInvoice).where(ProformaInvoice.base_number.like(f"INV-{year}-%")))).all()) + 1
    number = f"INV-{year}-{count:03d}"
    invoice = ProformaInvoice(
        number=number,
        base_number=number,
        version=1,
        kind=kind,
        request_id=request.id,
        quote_id=getattr(version, "quote_id", None) or getattr(order, "quote_id", None),
        user_id=request.user_id,
        customer_json=dumps(
            {
                "name": getattr(request, "name", None) or getattr(request, "contact_name", ""),
                "company": request.company,
                "email": request.email,
                "phone": request.phone,
                "country": request.country,
                "province": getattr(request, "province", None),
                "city": request.city,
                "address_line": getattr(request, "address_line", None),
            }
        ),
        items_json=dumps(
            [
                {
                    "title": "Damghan Baklava",
                    "order_basis": getattr(request, "order_basis", "weight"),
                    "weight_kg": request.weight_g / 1000,
                    "quantity": request.quantity,
                    "unit_price": str(version.unit_price),
                }
            ]
        ),
        unit_price=version.unit_price,
        shipping=version.shipping,
        discount=version.discount,
        additional_costs=version.additional_costs,
        subtotal=money(version.total) - money(version.shipping) + money(version.discount),
        total=version.total,
        currency=order.currency,
        status="final",
        notes=version.notes,
    )
    db.add(invoice)
    return invoice


def _ensure_open(quote: WholesaleQuote | ExportQuote) -> None:
    if quote.status in {QuoteStatus.ACCEPTED.value, QuoteStatus.CANCELLED.value, QuoteStatus.REJECTED.value, QuoteStatus.EXPIRED.value}:
        raise BadRequestError("Quote is no longer active")


def _current_version(quote: WholesaleQuote | ExportQuote):
    versions = sorted(quote.versions, key=lambda item: item.version)
    if not versions:
        raise NotFoundError("Quote version not found")
    return versions[-1]


def serialize_quote(quote: WholesaleQuote | ExportQuote, include_token: bool = False) -> dict:
    version = _current_version(quote) if quote.versions else None
    data = {
        "id": quote.id,
        "quote_number": quote.quote_number,
        "status": quote.status,
        "currency": quote.currency,
        "current_version": quote.current_version,
        "versions": [
            {
                "version": item.version,
                "unit_price": str(item.unit_price),
                "discount": str(item.discount),
                "shipping": str(item.shipping),
                "additional_costs": str(item.additional_costs),
                "total": str(item.total),
                "expiry": item.expiry.isoformat() if item.expiry else None,
                "notes": item.notes,
                "terms": item.terms,
            }
            for item in sorted(quote.versions, key=lambda row: row.version)
        ],
        "current": None
        if not version
        else {
            "version": version.version,
            "unit_price": str(version.unit_price),
            "discount": str(version.discount),
            "shipping": str(version.shipping),
            "additional_costs": str(version.additional_costs),
            "total": str(version.total),
            "expiry": version.expiry.isoformat() if version.expiry else None,
            "notes": version.notes,
            "terms": version.terms,
        },
    }
    if include_token:
        data["access_token"] = quote.access_token
    return data


def can_access(record, user, token: str | None) -> None:
    if token and getattr(record, "access_token", None) == token:
        return
    if user and (user.role == "admin" or record.user_id == user.id or getattr(record, "email", None) == user.email):
        return
    raise ForbiddenError("You cannot access this record")


def serialize_request(item: WholesaleRequest | ExportRequest, include_token: bool = False) -> dict:
    data = {
        "id": item.id,
        "request_number": item.request_number,
        "kind": "wholesale" if isinstance(item, WholesaleRequest) else "export",
        "name": getattr(item, "name", None) or getattr(item, "contact_name", ""),
        "company": item.company,
        "email": item.email,
        "phone": item.phone,
        "country": item.country,
        "province": getattr(item, "province", None),
        "city": item.city,
        "address_line": getattr(item, "address_line", None),
        "order_basis": getattr(item, "order_basis", "weight"),
        "weight_g": item.weight_g,
        "weight_kg": item.weight_g / 1000,
        "quantity": item.quantity,
        "destination": item.destination,
        "status": item.status,
        "notes": getattr(item, "notes", None) or getattr(item, "additional_requirements", None),
        "admin_notes": getattr(item, "admin_notes", None),
        "converted_order_id": getattr(item, "converted_order_id", None),
        "currency": getattr(item, "currency", "IRR"),
        "created_at": item.created_at.isoformat() if item.created_at else None,
    }
    if include_token:
        data["access_token"] = item.access_token
    return data


ALLOWED_REQUEST_STATUSES = {item.value for item in RequestStatus}


async def update_request_status(db: AsyncSession, item: WholesaleRequest | ExportRequest, payload: RequestStatusIn) -> WholesaleRequest | ExportRequest:
    if payload.status not in ALLOWED_REQUEST_STATUSES:
        raise BadRequestError("Invalid status", details={"field": "status"})
    item.status = payload.status
    if payload.admin_notes is not None:
        item.admin_notes = payload.admin_notes
    kind = "wholesale" if isinstance(item, WholesaleRequest) else "export"
    await db.flush()
    await db.refresh(item)
    await emit(
        db,
        "WholesaleRequestStatusChanged" if kind == "wholesale" else "ExportRequestStatusChanged",
        user_id=item.user_id,
        user_email=item.email,
        title="Request status updated",
        body=f"{item.request_number} is now {item.status}.",
        data={"request_id": item.id, "status": item.status},
    )
    return item


def serialize_proforma(row: ProformaInvoice) -> dict:
    from app.utils.helpers import loads

    return {
        "id": row.id,
        "number": row.number,
        "base_number": row.base_number,
        "version": row.version,
        "kind": row.kind,
        "request_id": row.request_id,
        "quote_id": row.quote_id,
        "customer": loads(row.customer_json, {}),
        "items": loads(row.items_json, []),
        "unit_price": str(row.unit_price),
        "shipping": str(row.shipping),
        "discount": str(row.discount),
        "additional_costs": str(row.additional_costs),
        "subtotal": str(row.subtotal),
        "total": str(row.total),
        "currency": row.currency,
        "valid_until": row.valid_until.isoformat() if row.valid_until else None,
        "status": row.status,
        "notes": row.notes,
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }


async def generate_proforma(
    db: AsyncSession,
    item: WholesaleRequest | ExportRequest,
    payload: ProformaCreateIn,
    admin_id: str,
    kind: str,
) -> ProformaInvoice:
    unit_price = payload.unit_price
    if unit_price is None:
        price = await current_retail_price(db, item.product_id)
        unit_price = money(price.amount)
    quote_payload = QuoteCreateIn(
        unit_price=unit_price,
        shipping=payload.shipping,
        discount=payload.discount,
        additional_costs=payload.additional_costs,
        currency=payload.currency or getattr(item, "currency", "IRR"),
        notes=payload.notes,
    )
    if kind == "wholesale":
        existing_quote = await db.scalar(select(WholesaleQuote).where(WholesaleQuote.request_id == item.id).order_by(WholesaleQuote.created_at.desc()))
        if existing_quote:
            existing_quote = await db.scalar(
                select(WholesaleQuote).options(selectinload(WholesaleQuote.versions), selectinload(WholesaleQuote.request)).where(WholesaleQuote.id == existing_quote.id)
            )
            await add_quote_version(db, existing_quote, quote_payload, admin_id, item.weight_g, item.quantity)
            quote = existing_quote
        else:
            quote = await create_wholesale_quote(db, item.id, quote_payload, admin_id)
    else:
        existing_quote = await db.scalar(select(ExportQuote).where(ExportQuote.request_id == item.id).order_by(ExportQuote.created_at.desc()))
        if existing_quote:
            existing_quote = await db.scalar(
                select(ExportQuote).options(selectinload(ExportQuote.versions), selectinload(ExportQuote.request)).where(ExportQuote.id == existing_quote.id)
            )
            await add_quote_version(db, existing_quote, quote_payload, admin_id, item.weight_g, item.quantity)
            quote = existing_quote
        else:
            quote = await create_export_quote(db, item.id, quote_payload, admin_id)

    latest = (
        await db.scalars(
            select(ProformaInvoice)
            .where(ProformaInvoice.request_id == item.id, ProformaInvoice.kind == kind)
            .order_by(ProformaInvoice.version.desc())
        )
    ).first()
    year = datetime.now(UTC).year
    if latest:
        for old in (
            await db.scalars(select(ProformaInvoice).where(ProformaInvoice.base_number == latest.base_number, ProformaInvoice.status == "issued"))
        ).all():
            old.status = "superseded"
        version = latest.version + 1
        base = latest.base_number
        number = f"{base}-V{version}"
    else:
        count = len((await db.scalars(select(ProformaInvoice).where(ProformaInvoice.base_number.like(f"PF-{year}-%")))).all()) + 1
        base = f"PF-{year}-{count:03d}"
        version = 1
        number = base

    total = _quote_total(unit_price, item.weight_g, item.quantity, payload.discount, payload.shipping, payload.additional_costs)
    subtotal = money(total - money(payload.shipping) + money(payload.discount))
    invoice = ProformaInvoice(
        number=number,
        base_number=base,
        version=version,
        kind=kind,
        request_id=item.id,
        quote_id=quote.id,
        user_id=item.user_id,
        customer_json=dumps(
            {
                "name": getattr(item, "name", None) or getattr(item, "contact_name", ""),
                "company": item.company,
                "email": item.email,
                "phone": item.phone,
                "country": item.country,
                "province": getattr(item, "province", None),
                "city": item.city,
                "address_line": getattr(item, "address_line", None),
            }
        ),
        items_json=dumps(
            [
                {
                    "title": "Damghan Baklava",
                    "weight_g": item.weight_g,
                    "weight_kg": item.weight_g / 1000,
                    "quantity": item.quantity,
                    "order_basis": getattr(item, "order_basis", "weight"),
                    "unit_price": str(money(unit_price)),
                }
            ]
        ),
        unit_price=money(unit_price),
        shipping=money(payload.shipping),
        discount=money(payload.discount),
        additional_costs=money(payload.additional_costs),
        subtotal=subtotal,
        total=total,
        currency=quote_payload.currency,
        valid_until=datetime.now(UTC) + timedelta(days=payload.valid_days),
        status="issued",
        notes=payload.notes,
    )
    db.add(invoice)
    item.status = RequestStatus.AWAITING_CUSTOMER.value
    await db.flush()
    await db.refresh(invoice)
    await emit(
        db,
        "ProformaInvoiceCreated",
        user_id=item.user_id,
        user_email=item.email,
        title="Proforma invoice issued",
        body=f"Proforma {invoice.number} is ready for request {item.request_number}.",
        data={"proforma": invoice.number, "request_id": item.id},
    )
    return invoice
