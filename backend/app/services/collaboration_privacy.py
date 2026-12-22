"""Authenticated data-rights requests; never automatically erase commercial evidence."""
import hashlib
from typing import Literal

from pydantic import Field
from sqlalchemy import select

from app.exceptions import ConflictError, NotFoundError
from app.models import AuditLog, Ticket
from app.schemas.common import TicketCreateIn
from app.schemas.negotiation import ChangeIn
from app.services.negotiation import change
from app.services.notify import deliver_deferred_notifications
from app.services.support_service import create_ticket
from app.utils.helpers import dumps, loads


class DataRequestIn(ChangeIn):
    client_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{16,64}$")
    kind: Literal["copy", "correction", "erasure"]
    note: str = Field(min_length=4, max_length=2000)
    locale: Literal["fa", "en", "ar", "tr"] = "fa"


SUBJECTS = {"fa": "درخواست بررسی داده‌های اتاق خصوصی", "en": "Private room data review request", "ar": "طلب مراجعة بيانات الغرفة الخاصة", "tr": "Özel oda verisi inceleme talebi"}


async def request_review(db, room, user, payload):
    digest = hashlib.sha256(dumps({"kind": payload.kind, "note": payload.note}).encode()).hexdigest()
    previous = await db.scalar(select(AuditLog).where(
        AuditLog.actor_id == user.id, AuditLog.entity_id == room.id,
        AuditLog.action == "collaboration.data_request",
        AuditLog.after_json.contains('"client_id": "' + payload.client_id + '"', autoescape=True),
    ).limit(1))
    if previous:
        saved = loads(previous.after_json)
        if saved["digest"] != digest:
            raise ConflictError("A retry cannot change the original data request")
        ticket = await db.get(Ticket, saved["ticket_id"])
    else:
        await change(db, room, payload.revision, user, "data_request")
        ticket = await create_ticket(db, TicketCreateIn(category="request", subject=SUBJECTS[payload.locale],
            message=f"{payload.kind}\nRoom: {room.id}\n/{room.kind}/{room.request_id}\n\n{payload.note}"), user,
            defer_commit=True, idempotency_key=f"room-data:{room.id}:{user.id}:{payload.client_id}")
        db.add(AuditLog(actor_id=user.id, action="collaboration.data_request", entity_type="negotiation", entity_id=room.id,
            after_json=dumps({"client_id": payload.client_id, "digest": digest, "ticket_id": ticket.id, "kind": payload.kind})))
        await db.commit()
        await deliver_deferred_notifications(db)
    if not ticket:
        raise NotFoundError()
    return {"id": ticket.id, "ticket_number": ticket.ticket_number, "status": ticket.status}
