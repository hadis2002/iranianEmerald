"""Private, revision-controlled negotiation, independent of email/voice/AI providers."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

from sqlalchemy import select, update

from app.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.models import (
    AuditLog,
    ExportRequest,
    NegotiationMessage,
    NegotiationOffer,
    NegotiationRoom,
    Packaging,
    WholesaleRequest,
)
from app.schemas.common import QuoteCreateIn
from app.services.incoterms import validate_transport
from app.services.pricing_service import get_packaging, validate_item_rules
from app.services.publications import check_market
from app.services.sales import Sale, check_total, utc
from app.utils.helpers import dumps, loads, money, price_for_weight


async def parent(db, kind, request_id, user, *, lock=False):
    model = {"wholesale": WholesaleRequest, "export": ExportRequest}.get(kind)
    if model is None:
        raise NotFoundError()
    stmt = (
        select(model)
        .where(model.id == request_id)
        .execution_options(populate_existing=True)
    )
    item = await db.scalar(stmt.with_for_update() if lock else stmt)
    # Do not expose existence or accept guest access tokens for private collaboration.
    if (
        not item
        or not item.user_id
        or (user.role != "admin" and item.user_id != user.id)
    ):
        raise NotFoundError()
    if getattr(item, "channel", "export") == "retail":
        raise ForbiddenError("Negotiation is unavailable for retail")
    return item


async def room_for(db, kind, request_id, user):
    item = await parent(db, kind, request_id, user, lock=True)
    room = await db.scalar(
        select(NegotiationRoom).where(
            NegotiationRoom.kind == kind, NegotiationRoom.request_id == request_id
        )
    )
    if not room:
        if (
            item.status not in {"submitted", "under_review", "info_requested"}
            or item.converted_order_id
        ):
            raise BadRequestError("Start negotiation before issuing a proforma")
        room = NegotiationRoom(kind=kind, request_id=request_id, buyer_id=item.user_id)
        db.add(room)
        await db.flush()
    return item, room


async def access(db, room_id, user):
    room = await db.get(NegotiationRoom, room_id, populate_existing=True)
    if not room:
        raise NotFoundError()
    item = await parent(db, room.kind, room.request_id, user)
    return item, room


def role(user):
    return "seller" if user.role == "admin" else "buyer"


async def change(db, room, expected, user, action, *, commercial=False):
    if commercial and room.finalized_at:
        raise ConflictError("Negotiation is finalized")
    result = await db.execute(
        update(NegotiationRoom)
        .where(NegotiationRoom.id == room.id, NegotiationRoom.revision == expected)
        .values(revision=expected + 1)
        .execution_options(synchronize_session=False)
    )
    if result.rowcount != 1:
        raise ConflictError("Room changed; refresh before retrying")
    room.revision = expected + 1
    db.add(
        AuditLog(
            actor_id=user.id,
            action="negotiation." + action,
            entity_type="negotiation",
            entity_id=room.id,
            after_json=dumps({"revision": room.revision}),
        )
    )


def message_out(row):
    return {
        "id": row.id,
        "sequence": row.sequence,
        "role": row.role,
        "author_id": row.author_id,
        "body": row.body,
        "language": row.language,
        "meeting_at": row.meeting_at,
        "file_name": row.file_name,
        "media": row.media,
        "created_at": row.created_at,
    }


def offer_out(row):
    status = row.status
    if status in {"proposed", "agreed"} and utc(row.expires_at) <= datetime.now(UTC):
        status = "expired"
    return {
        "version": row.version,
        "role": row.role,
        "author_id": row.author_id,
        "terms": loads(row.data_json),
        "status": status,
        "expires_at": row.expires_at,
        "buyer_approved_at": row.buyer_approved_at,
        "seller_approved_at": row.seller_approved_at,
        "buyer_approved_by": row.buyer_approved_by,
        "seller_approved_by": row.seller_approved_by,
        "created_at": row.created_at,
    }


async def snapshot(db, room, item, *, before=0):
    from app.config import settings
    from app.services.collaboration import consents
    from app.services.voice import configured

    stmt = select(NegotiationOffer).where(NegotiationOffer.room_id == room.id)
    if before:
        stmt = stmt.where(NegotiationOffer.version < before)
    offers = (
        await db.scalars(stmt.order_by(NegotiationOffer.version.desc()).limit(21))
    ).all()
    sale = Sale(getattr(item, "channel", "export"), item.country)
    pack = await db.get(Packaging, item.packaging_id)
    return {
        "id": room.id,
        "kind": room.kind,
        "request_id": room.request_id,
        "number": item.request_number,
        "revision": room.revision,
        "current_offer": room.current_offer,
        "finalized_at": room.finalized_at,
        "currency": Sale(getattr(item, "channel", "export"), item.country).currency,
        "contract_required": Sale(
            getattr(item, "channel", "export"), item.country
        ).contract,
        "weight_g": item.weight_g,
        "quantity": item.quantity,
        "packaging_code": pack.code if pack else "",
        "packaging_channel": sale.packaging_channel,
        "offers": [offer_out(row) for row in offers[:20]],
        "more_offers": len(offers) > 20,
        "consents": await consents(db, room.id),
        "capabilities": {
            "text": True,
            "files": True,
            "meetings": True,
            "voice": configured(),
            "ai": settings.ai_enabled,
        },
    }


async def add_message(
    db, room, payload, user, *, content=None, file_name=None, media=None
):
    old = await db.scalar(
        select(NegotiationMessage).where(
            NegotiationMessage.room_id == room.id,
            NegotiationMessage.author_id == user.id,
            NegotiationMessage.client_id == payload.client_id,
        )
    )
    if old:
        if (
            old.body != payload.body
            or old.language != payload.language
            or (
                (utc(old.meeting_at) if old.meeting_at else None)
                != (utc(payload.meeting_at) if payload.meeting_at else None)
            )
            or old.file_name != file_name
            or old.media != media
        ):
            raise ConflictError("Retry key has different content")
        if (
            content is not None
            and await db.scalar(
                select(NegotiationMessage.content).where(
                    NegotiationMessage.id == old.id
                )
            )
            != content
        ):
            raise ConflictError("Retry key has different content")
        return old
    if payload.meeting_at and utc(payload.meeting_at) <= datetime.now(UTC):
        raise BadRequestError("Meeting must be in the future")
    await change(db, room, payload.revision, user, "message")
    row = NegotiationMessage(
        room_id=room.id,
        author_id=user.id,
        role=role(user),
        sequence=room.revision,
        client_id=payload.client_id,
        body=payload.body,
        language=payload.language,
        meeting_at=payload.meeting_at,
        content=content,
        file_name=file_name,
        media=media,
    )
    db.add(row)
    await db.flush()
    await notify(db, room, user)
    return row


def validate_terms(item, terms):
    sale = Sale(getattr(item, "channel", "export"), item.country)
    if terms.currency != sale.currency:
        raise BadRequestError("Currency does not match request")
    expiry = (
        utc(terms.expiry)
        if terms.expiry
        else datetime.now(UTC) + timedelta(days=terms.valid_days)
    )
    if expiry <= datetime.now(UTC):
        raise BadRequestError("Offer has expired")
    if sale.contract:
        if not terms.incoterm or not terms.named_place or not terms.terms:
            raise BadRequestError("Delivery rule, place and terms required")
        validate_transport(terms.incoterm, terms.transport_mode)
    elif terms.incoterm or terms.named_place or terms.transport_mode:
        raise BadRequestError("Incoterms unavailable for domestic wholesale")
    if terms.additional_costs and not terms.notes:
        raise BadRequestError("Explain additional charges")
    values = (
        terms.unit_price,
        terms.shipping,
        terms.packaging_cost,
        terms.additional_costs,
    )
    if sale.currency == "IRR" and any(v != v.to_integral_value() for v in values):
        raise BadRequestError("IRR amounts must be whole rials")
    total = money(
        price_for_weight(
            terms.unit_price, item.weight_g, item.quantity, terms.packaging_cost
        )
        + terms.shipping
        + terms.additional_costs
    )
    check_total(total, sale.currency)
    return expiry, total


async def propose(db, room, item, payload, user):
    if item.converted_order_id or item.status not in {
        "submitted",
        "under_review",
        "info_requested",
    }:
        raise ConflictError("Request is no longer open for negotiation")
    sale = Sale(getattr(item, "channel", "export"), item.country)
    weight = payload.line.weight_g if payload.line else item.weight_g
    quantity = payload.line.quantity if payload.line else item.quantity
    pack = (
        await get_packaging(db, payload.line.packaging_code, sale.packaging_channel)
        if payload.line
        else await db.get(Packaging, item.packaging_id)
    )
    if (
        not pack
        or not pack.is_active
        or sale.packaging_channel not in loads(pack.allowed_channels_json, [])
    ):
        raise BadRequestError("Packaging unavailable")
    validate_item_rules(pack, weight, quantity)
    await check_market(db, sale, weight * quantity)
    proposed = SimpleNamespace(
        channel=sale.channel, country=sale.country, weight_g=weight, quantity=quantity
    )
    expiry, total = validate_terms(proposed, payload.terms)
    await change(db, room, payload.revision, user, "offer", commercial=True)
    previous = await db.scalar(
        select(NegotiationOffer).where(
            NegotiationOffer.room_id == room.id,
            NegotiationOffer.version == room.current_offer,
        )
    )
    if previous:
        previous.status = "superseded"
        # Historic approvals remain evidence for that version only; never carry over.
    room.current_offer += 1
    data = payload.terms.model_dump(mode="json")
    data.update(
        expiry=expiry.isoformat(),
        reviewed=False,
        total=str(total),
        weight_g=weight,
        quantity=quantity,
        packaging_id=pack.id,
        packaging_code=pack.code,
    )
    row = NegotiationOffer(
        room_id=room.id,
        version=room.current_offer,
        author_id=user.id,
        role=role(user),
        data_json=dumps(data),
        expires_at=expiry,
    )
    db.add(row)
    await db.flush()
    await notify(db, room, user)
    return row


async def decide(db, room, payload, user):
    if payload.version != room.current_offer:
        raise ConflictError("Offer is no longer current")
    row = await db.scalar(
        select(NegotiationOffer).where(
            NegotiationOffer.room_id == room.id,
            NegotiationOffer.version == payload.version,
        )
    )
    if not row or row.status != "proposed" or utc(row.expires_at) <= datetime.now(UTC):
        raise ConflictError("Offer is not open")
    await change(db, room, payload.revision, user, payload.action, commercial=True)
    if payload.action == "reject":
        row.status = "rejected"
    else:
        side = role(user)
        setattr(row, side + "_approved_by", user.id)
        setattr(row, side + "_approved_at", datetime.now(UTC))
        if row.buyer_approved_by and row.seller_approved_by:
            row.status = "agreed"
    await db.flush()
    await notify(db, room, user)
    return row


async def notify(db, room, user):
    from app.services.notify import emit

    await emit(
        db,
        "NegotiationUpdated",
        user_id=room.buyer_id if role(user) == "seller" else None,
        notify_admins=role(user) == "buyer",
        title="Private trade update",
        body="Review your private trade room.",
        data={
            "request_id": room.request_id,
            "kind": room.kind,
            "revision": room.revision,
        },
        idempotency_key=f"negotiation:{room.id}:{room.revision}",
        defer_commit=True,
    )


async def agreed_terms(db, room):
    row = await db.scalar(
        select(NegotiationOffer).where(
            NegotiationOffer.room_id == room.id,
            NegotiationOffer.version == room.current_offer,
        )
    )
    if not row or row.status != "agreed" or utc(row.expires_at) <= datetime.now(UTC):
        raise ConflictError("Both parties must approve the current unexpired offer")
    data = loads(row.data_json)
    return row, QuoteCreateIn.model_validate(
        {k: v for k, v in data.items() if k in QuoteCreateIn.model_fields}
    )
