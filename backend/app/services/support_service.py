from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import ForbiddenError
from app.models import FAQ, Order, Ticket, TicketMessage, User
from app.schemas.common import TicketCreateIn
from app.services.notify import emit
from app.utils.helpers import generate_number, loads, localized


async def create_ticket(db: AsyncSession, payload: TicketCreateIn, user: User | None, *, defer_commit: bool = False, idempotency_key: str | None = None) -> Ticket:
    if payload.order_id:
        order = await db.get(Order, payload.order_id)
        if not user or not order or order.user_id != user.id:
            raise ForbiddenError()
    ticket = Ticket(
        ticket_number=generate_number("TK"),
        user_id=user.id if user else None,
        guest_email=str(payload.guest_email) if payload.guest_email else (user.email if user else None),
        category=payload.category,
        subject=payload.subject,
        status="open",
        order_id=payload.order_id,
    )
    db.add(ticket)
    await db.flush()
    db.add(
        TicketMessage(
            ticket_id=ticket.id,
            author_id=user.id if user else None,
            is_admin=False,
            body=payload.message,
        )
    )
    await db.flush()
    await db.refresh(ticket)
    await emit(
        db,
        "TicketCreated",
        user_id=user.id if user else None,
        user_email=ticket.guest_email,
        title="Support ticket opened",
        body=f"{ticket.ticket_number}: {ticket.subject}",
        notify_admins=True,
        data={"ticket_id": ticket.id},
        defer_commit=defer_commit,
        idempotency_key=idempotency_key,
    )
    return ticket


def ensure_ticket_access(ticket: Ticket, user: User | None) -> None:
    if not user:
        raise ForbiddenError("Authentication required")
    if user.role == "admin":
        return
    if ticket.user_id != user.id:
        raise ForbiddenError("You cannot access this ticket")


async def answer_faq(db: AsyncSession, question: str, locale: str) -> dict:
    faqs = (await db.scalars(select(FAQ).where(FAQ.is_active.is_(True)))).all()
    q = question.lower()
    best = None
    best_score = 0
    for faq in faqs:
        keywords = [str(k).lower() for k in loads(faq.keywords_json, [])]
        title = localized(faq.question_json, locale).lower()
        score = sum(1 for word in q.split() if word in title)
        score += sum(2 for key in keywords if key and key in q)
        if score > best_score:
            best = faq
            best_score = score
    if not best or best_score == 0:
        return {
            "answered": False,
            "message": "no_match",
            "faq": None,
        }
    return {
        "answered": True,
        "faq": {
            "id": best.id,
            "category": best.category,
            "question": localized(best.question_json, locale),
            "answer": localized(best.answer_json, locale),
        },
    }


def serialize_ticket(ticket: Ticket) -> dict:
    return {
        "id": ticket.id,
        "user_id": ticket.user_id,
        "ticket_number": ticket.ticket_number,
        "category": ticket.category,
        "subject": ticket.subject,
        "status": ticket.status,
        "order_id": ticket.order_id,
        "created_at": ticket.created_at.isoformat() if ticket.created_at else None,
        "messages": [
            {
                "id": msg.id,
                "is_admin": msg.is_admin,
                "body": msg.body,
                "sticker": (loads(msg.attachments_json, {}) or {}).get("sticker"),
                "created_at": msg.created_at.isoformat() if msg.created_at else None,
            }
            for msg in sorted(ticket.messages, key=lambda row: row.created_at)
        ],
    }
