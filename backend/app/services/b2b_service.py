from datetime import UTC, datetime, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.models import (
    AuditLog,
    ExportQuote,
    ExportQuoteVersion,
    ExportRequest,
    Order,
    OrderItem,
    Packaging,
    ProformaInvoice,
    QuoteStatus,
    RequestStatus,
    WholesaleQuote,
    WholesaleQuoteVersion,
    WholesaleRequest,
)
from app.schemas.common import (
    ExportRequestIn,
    QuoteCreateIn,
    RequestStatusIn,
    WholesaleRequestIn,
)
from app.services.contracts import initial_contract
from app.services.notify import emit
from app.services.pricing_service import (
    current_retail_price,
    get_packaging,
    get_product,
    validate_item_rules,
)
from app.services.publications import check_market
from app.services.sales import Sale, check_total, snapshot, utc
from app.utils.helpers import (
    dumps,
    generate_number,
    loads,
    money,
    price_for_weight,
    random_token,
)


def _measure_for_pack(payload, pack) -> tuple[int, int, str]:
    weight = payload.weight_g or pack.min_weight_g
    validate_item_rules(pack, weight, payload.quantity)
    return weight, payload.quantity, payload.order_basis


def request_sale(item):
    return Sale(getattr(item, "channel", "export"), item.country)


async def create_wholesale_request(db: AsyncSession, payload: WholesaleRequestIn, user_id: str | None) -> WholesaleRequest:
    product = await get_product(db, payload.product_slug)
    sale = Sale(payload.channel, payload.country)
    await sale.check_open(db)
    if not sale.review:
        raise BadRequestError("Use direct checkout")
    if sale.contract and not user_id:
        raise ForbiddenError("A customer account is required for contracts")
    pack = await get_packaging(db, payload.packaging_code, sale.packaging_channel)
    weight_g, quantity, basis = _measure_for_pack(payload, pack)
    if sale.channel == "retail" and payload.business:
        raise BadRequestError("Business details are not requested for retail")
    await check_market(db, sale, weight_g * quantity)
    request = WholesaleRequest(
        details_json=payload.business.model_dump_json() if payload.business else None,
        channel=sale.channel,
        request_number=generate_number("WS" if sale.channel == "wholesale" else "RT"),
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
    await Sale("export", payload.country).check_open(db)
    if not user_id:
        raise ForbiddenError("A customer account is required for contracts")
    pack = await get_packaging(db, payload.packaging_code, "export")
    weight_g, quantity, basis = _measure_for_pack(payload, pack)
    await check_market(db, Sale("export", payload.country), weight_g * quantity)
    request = ExportRequest(
        details_json=payload.business.model_dump_json() if payload.business else None,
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


async def _issue(db: AsyncSession, request_model, request_id: str, payload: QuoteCreateIn,
                 admin_id: str, expected_quote=None, *, revise=False):
    item = await db.scalar(select(request_model).where(request_model.id == request_id)
                           .with_for_update().execution_options(populate_existing=True))
    if not item:
        raise NotFoundError("Request not found")
    if item.converted_order_id or item.status not in {"submitted", "under_review", "awaiting_customer", "quoted"}:
        raise BadRequestError("Request is not open")
    sale = request_sale(item)
    from app.models import NegotiationRoom
    from app.services.incoterms import validate_transport
    from app.services.negotiation import agreed_terms

    room = await db.scalar(select(NegotiationRoom).where(
        NegotiationRoom.kind == ("export" if sale.channel == "export" else "wholesale"),
        NegotiationRoom.request_id == item.id).with_for_update().execution_options(populate_existing=True))
    agreement = None
    if room:
        if room.finalized_at:
            raise ConflictError("Negotiation has already been finalized")
        agreement, approved = await agreed_terms(db, room)
        fields = ("unit_price", "shipping", "packaging_cost", "additional_costs", "currency",
                  "expiry", "terms", "notes", "incoterm", "named_place", "transport_mode")
        if any(getattr(payload, k) != getattr(approved, k) for k in fields):
            raise ConflictError("Proforma must match the mutually approved offer")
        accepted=loads(agreement.data_json)
        original=loads(item.details_json,{})
        original.setdefault('initial_line',{'weight_g':item.weight_g,'quantity':item.quantity,'packaging_id':item.packaging_id})
        item.details_json=dumps(original)
        item.weight_g=accepted['weight_g']
        item.quantity=accepted['quantity']
        item.packaging_id=accepted['packaging_id']
    await sale.check_open(db)
    if not payload.reviewed:
        raise BadRequestError("Confirm production, delivery and regulatory review")
    if payload.currency and payload.currency != sale.currency:
        raise BadRequestError("Currency does not match destination")
    if sale.contract:
        if not (payload.incoterm and payload.named_place and payload.terms):
            raise BadRequestError("Named delivery place and contract terms required")
        validate_transport(payload.incoterm, payload.transport_mode)
    elif payload.incoterm or payload.named_place or payload.transport_mode:
        raise BadRequestError("Incoterms unavailable for this sale")
    if payload.additional_costs and not payload.notes:
        raise BadRequestError("Explain additional charges")
    now = datetime.now(UTC)
    expiry = utc(payload.expiry) if payload.expiry else now + timedelta(days=payload.valid_days)
    if expiry <= now:
        raise BadRequestError("Expiry must be in the future")
    product = await get_product(db)
    pack = await db.get(Packaging, item.packaging_id)
    if not pack or product.id != item.product_id or not pack.is_active or sale.packaging_channel not in loads(pack.allowed_channels_json, []):
        raise BadRequestError("Product or packaging unavailable")
    validate_item_rules(pack, item.weight_g, item.quantity)
    template_version = await check_market(db, sale, item.weight_g * item.quantity)
    unit = payload.unit_price
    if unit is None:
        unit = (await current_retail_price(db, item.product_id, sale.currency, sale.channel)).amount
    subtotal = price_for_weight(unit, item.weight_g, item.quantity, payload.packaging_cost)
    total = money(subtotal + payload.shipping + payload.additional_costs)
    check_total(total, sale.currency)
    if agreement and total!=Decimal(loads(agreement.data_json)['total']):
        raise ConflictError('Approved total does not match the frozen line')

    export = sale.channel == "export"
    model, version_model = (ExportQuote, ExportQuoteVersion) if export else (WholesaleQuote, WholesaleQuoteVersion)
    quote = await db.scalar(select(model).where(model.request_id == item.id).order_by(model.created_at.desc())
                            .limit(1).with_for_update().execution_options(populate_existing=True))
    if expected_quote and (not quote or quote.id != expected_quote):
        raise BadRequestError("Quote is no longer current")
    if quote:
        if not revise or quote.status not in {"sent", "viewed", "revision_requested", "expired"}:
            raise BadRequestError("Use the existing quote revision workflow")
        quote.current_version += 1
        quote.status = "sent"
        quote.currency = sale.currency
    else:
        quote = model(quote_number=generate_number("EQ" if export else "WQ"), request_id=item.id,
                      user_id=item.user_id, access_token=random_token(24), current_version=1,
                      status="sent", currency=sale.currency)
        db.add(quote)
    await db.flush()
    version = quote.current_version
    db.add(version_model(quote_id=quote.id, version=version, unit_price=unit, shipping=payload.shipping,
                         additional_costs=payload.additional_costs, total=total, expiry=expiry,
                         notes=payload.notes, terms=payload.terms, created_by=admin_id))
    base = f"PF-{quote.quote_number}"
    previous = await db.scalar(select(ProformaInvoice).where(
        ProformaInvoice.quote_id == quote.id, ProformaInvoice.status == "issued"
    ).with_for_update())
    if previous:
        previous.status = "superseded"
        base = previous.base_number
    details = {"template_version": template_version, "incoterm": payload.incoterm, "named_place": payload.named_place,
               "transport_mode": payload.transport_mode,
               "agreement": {"room_id": room.id, "version": agreement.version,
                             "terms": loads(agreement.data_json),
                             "buyer_approved_by": agreement.buyer_approved_by,
                             "seller_approved_by": agreement.seller_approved_by} if agreement else None,
               "terms": payload.terms, "seller": (await snapshot(db, sale))["seller"]}
    customer = {key: getattr(item, key) for key in ("company", "email", "phone", "country", "province", "city", "address_line")}
    customer["name"] = item.contact_name if export else item.name
    invoice = ProformaInvoice(
        number=base if version == 1 else f"{base}-V{version}", base_number=base, version=version,
        kind=sale.channel, request_id=item.id, quote_id=quote.id, user_id=item.user_id,
        customer_json=dumps(customer), details_json=dumps(details),
        items_json=dumps([{"title": product.slug, "packaging_code": pack.code,"packaging_title":loads(pack.title_json),
                           "packaging_extra": str(payload.packaging_cost), "weight_g": item.weight_g,
                           "weight_kg": str(Decimal(item.weight_g) / 1000), "quantity": item.quantity,
                           "unit_price": str(unit),"line_total":str(subtotal)}]),
        unit_price=unit, shipping=payload.shipping, additional_costs=payload.additional_costs,
        subtotal=subtotal, total=total, currency=sale.currency, valid_until=expiry,
        status="issued", notes=payload.notes,
    )
    db.add(invoice)
    if room:
        room.finalized_at = now
    item.status = "awaiting_customer"
    db.add(AuditLog(actor_id=admin_id, action="proforma.issue", entity_type="quote",
                    entity_id=quote.id, after_json=dumps({"version": version, "number": invoice.number})))
    await db.flush()
    await emit(db, "ProformaInvoiceCreated", user_id=item.user_id, user_email=item.email,
               title="Proforma invoice issued", body=invoice.number,
               data={"proforma": invoice.number, "request_id": item.id},
               idempotency_key=f"proforma:{invoice.id}")
    return quote, invoice


async def create_wholesale_quote(db, request_id, payload, admin_id):
    return (await _issue(db, WholesaleRequest, request_id, payload, admin_id))[0]


async def create_export_quote(db, request_id, payload, admin_id):
    return (await _issue(db, ExportRequest, request_id, payload, admin_id))[0]


async def add_quote_version(db, quote, payload, admin_id):
    await _issue(db, type(quote.request), quote.request_id, payload, admin_id, quote.id, revise=True)


async def generate_proforma(db, item, payload, admin_id, kind):
    return (await _issue(db, type(item), item.id, payload, admin_id, revise=True))[1]


async def request_revision(db: AsyncSession, quote: WholesaleQuote | ExportQuote, message: str) -> None:
    await db.refresh(quote, attribute_names=["status"], with_for_update=True)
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


async def accept_quote_and_order(db: AsyncSession, quote: WholesaleQuote | ExportQuote, expected_version: int, terms_version: int) -> Order:
    request = quote.request
    await db.refresh(request, with_for_update=True)
    await db.refresh(quote, attribute_names=["status", "current_version"], with_for_update=True)
    _ensure_open(quote)
    if quote.current_version != expected_version:
        raise ConflictError("Quote changed. Review the latest version")
    if request.converted_order_id or request.status != "awaiting_customer":
        raise BadRequestError("Request is not open")
    sale = request_sale(request)
    await sale.check_open(db)
    version = _current_version(quote)
    pf = await db.scalar(select(ProformaInvoice).where(
        ProformaInvoice.quote_id == quote.id, ProformaInvoice.version == quote.current_version,
        ProformaInvoice.status == "issued").with_for_update())
    if not pf or version.version != pf.version or pf.total != version.total or pf.currency != sale.currency:
        raise BadRequestError("Current proforma required")
    if not pf.valid_until or utc(pf.valid_until) <= datetime.now(UTC):
        quote.status = pf.status = "expired"
        await db.commit()
        raise BadRequestError("This quote has expired")
    pf.status = "accepted"
    quote.status = "accepted"
    channel = sale.channel
    trade = await snapshot(db, sale)
    trade.update(loads(pf.details_json, {}))
    trade["consent"] = await check_market(db, sale, request.weight_g * request.quantity, terms_version)
    trade["proforma_until"] = utc(pf.valid_until).isoformat()
    trade["business"] = loads(request.details_json, {})
    trade.update(proforma=pf.number, proforma_id=pf.id, additional_costs=str(pf.additional_costs),
                 version=pf.version, contract_status="draft" if sale.contract else None)
    if sale.contract:
        trade["contract"] = initial_contract(pf, trade)
    line = loads(pf.items_json, [])[0]
    order = Order(
        order_number=generate_number("DMG"),
        tracking_token=random_token(24),
        user_id=quote.user_id,
        channel=channel,
        trade_json=dumps(trade),
        status="awaiting_contract" if sale.contract else "pending_confirmation",
        guest_email=request.email,
        customer_json=dumps(
            {
                "name": getattr(request, "name", None) or getattr(request, "contact_name", ""),
                "company": request.company,
                "email": request.email,
                "phone": request.phone,
            }
        ),
        address_json=dumps({"country": request.country, "city": request.city, "province": request.province, "line1": request.address_line or request.destination, "phone": request.phone, "full_name": request.company}),
        subtotal=pf.subtotal,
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
            packaging_extra=Decimal(line["packaging_extra"]),
            line_total=pf.subtotal,
            product_snapshot_json=dumps({**line, "channel": channel, "quote": quote.quote_number, "version": version.version}),
        )
    )
    request.converted_order_id = order.id
    request.status = RequestStatus.CONVERTED.value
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
    await db.refresh(quote.request, with_for_update=True)
    await db.refresh(quote, attribute_names=["status"], with_for_update=True)
    _ensure_open(quote)
    pf = await db.scalar(select(ProformaInvoice).where(
        ProformaInvoice.quote_id == quote.id, ProformaInvoice.status == "issued").with_for_update())
    if pf:
        pf.status = "rejected"
    quote.status = QuoteStatus.REJECTED.value
    if quote.request:
        quote.request.status = RequestStatus.CUSTOMER_DECLINED.value
    await db.commit()
    await db.refresh(quote)
    return quote


def _ensure_open(quote):
    if quote.status not in {"sent", "viewed"}:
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
        "request_id": quote.request_id,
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
    if user and (user.role == "admin" or record.user_id == user.id):
        return
    raise ForbiddenError("You cannot access this record")


def serialize_request(item: WholesaleRequest | ExportRequest, include_token: bool = False) -> dict:
    data = {
        "id": item.id,
        "request_number": item.request_number,
        "kind": getattr(item, "channel", "export"),
        "business": loads(item.details_json, {}),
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

        "converted_order_id": getattr(item, "converted_order_id", None),
        "currency": getattr(item, "currency", "IRR" if item.country == "IR" else "USD"),
        "created_at": item.created_at.isoformat() if item.created_at else None,
    }
    if include_token:
        data["access_token"] = item.access_token
    return data


ALLOWED_REQUEST_STATUSES = {item.value for item in RequestStatus}


async def update_request_status(db: AsyncSession, item: WholesaleRequest | ExportRequest, payload: RequestStatusIn) -> WholesaleRequest | ExportRequest:
    await db.refresh(item, with_for_update=True)
    if item.converted_order_id or item.status not in {"submitted", "under_review", "info_requested"} or payload.status not in {"under_review", "info_requested", "rejected", "cancelled"}:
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
        "order_id": row.order_id,
        "details": loads(row.details_json, {}),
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
