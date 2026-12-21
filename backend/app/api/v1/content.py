from fastapi import APIRouter
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.deps import CurrentUser, DbSession, OptionalUser
from app.exceptions import NotFoundError
from app.models import FAQ, Article, HomepageSection, Page, Ticket, TicketMessage
from app.models.cms import ContactMessage
from app.schemas.common import ContactIn, FAQAskIn, TicketCreateIn, TicketMessageIn
from app.services.notify import emit
from app.services.support_service import (
    answer_faq,
    create_ticket,
    ensure_ticket_access,
    serialize_ticket,
)
from app.utils.helpers import dumps, loads, localized
from app.ws.hub import hub

router = APIRouter(tags=["content"])


@router.get("/faq")
async def list_faq(db: DbSession, locale: str = "fa"):
    rows = (await db.scalars(select(FAQ).where(FAQ.is_active.is_(True)).order_by(FAQ.sort_order))).all()
    return [
        {
            "id": item.id,
            "category": item.category,
            "question": localized(item.question_json, locale),
            "answer": localized(item.answer_json, locale),
        }
        for item in rows
    ]


@router.post("/faq/ask")
async def ask_faq(payload: FAQAskIn, db: DbSession):
    return await answer_faq(db, payload.question, payload.locale)


@router.post("/tickets")
async def open_ticket(payload: TicketCreateIn, db: DbSession, user: OptionalUser):
    ticket = await create_ticket(db, payload, user)
    ticket = await db.scalar(select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket.id))
    return serialize_ticket(ticket)


@router.get("/tickets")
async def my_tickets(db: DbSession, user: CurrentUser):
    rows = (
        await db.scalars(
            select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.user_id == user.id).order_by(Ticket.created_at.desc())
        )
    ).all()
    return [serialize_ticket(row) for row in rows]


@router.get("/tickets/{ticket_id}")
async def ticket_detail(ticket_id: str, db: DbSession, user: CurrentUser):
    ticket = await db.scalar(select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket_id))
    if not ticket:
        raise NotFoundError("Ticket not found")
    ensure_ticket_access(ticket, user)
    return serialize_ticket(ticket)


@router.post("/tickets/{ticket_id}/messages")
async def ticket_reply(ticket_id: str, payload: TicketMessageIn, db: DbSession, user: CurrentUser):
    ticket = await db.scalar(select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket_id))
    if not ticket:
        raise NotFoundError("Ticket not found")
    ensure_ticket_access(ticket, user)
    attachments = dumps({"sticker": payload.sticker}) if payload.sticker else "[]"
    message = TicketMessage(
        ticket_id=ticket.id,
        author_id=user.id,
        is_admin=user.role == "admin",
        body=payload.body or payload.sticker or "",
        attachments_json=attachments,
    )
    db.add(message)
    if user.role != "admin":
        ticket.status = "open"
    await db.flush()
    message_id = message.id
    await db.commit()
    db.expunge_all()
    ticket = await db.scalar(select(Ticket).options(selectinload(Ticket.messages)).where(Ticket.id == ticket_id))
    data = serialize_ticket(ticket)
    await hub.broadcast(ticket.id, {"type": "message", "ticket": data})
    if user.role != "admin":
        await emit(
            db, "TicketReplyCreated", notify_admins=True, title="New ticket reply",
            body=ticket.ticket_number, data={"ticket_id": ticket.id, "message_id": message_id},
            idempotency_key=f"ticket-reply:{message_id}",
        )
    return data


@router.get("/articles")
async def list_articles(db: DbSession, locale: str = "fa"):
    rows = (await db.scalars(select(Article).where(Article.is_published.is_(True)).order_by(Article.published_at.desc()))).all()
    return [
        {
            "id": item.id,
            "slug": item.slug,
            "title": localized(item.title_json, locale),
            "excerpt": localized(item.excerpt_json, locale),
            "cover_image": item.cover_image,
            "published_at": item.published_at.isoformat() if item.published_at else None,
        }
        for item in rows
    ]


@router.get("/articles/{slug}")
async def article_detail(slug: str, db: DbSession, locale: str = "fa"):
    item = await db.scalar(select(Article).where(Article.slug == slug, Article.is_published.is_(True)))
    if not item:
        raise NotFoundError("Article not found")
    return {
        "id": item.id,
        "slug": item.slug,
        "title": localized(item.title_json, locale),
        "excerpt": localized(item.excerpt_json, locale),
        "body": localized(item.body_json, locale),
        "cover_image": item.cover_image,
        "published_at": item.published_at.isoformat() if item.published_at else None,
    }


@router.get("/pages/{slug}")
async def page_detail(slug: str, db: DbSession, locale: str = "fa"):
    item = await db.scalar(select(Page).where(Page.slug == slug, Page.is_published.is_(True)))
    if not item:
        raise NotFoundError("Page not found")
    return {
        "slug": item.slug,
        "title": localized(item.title_json, locale),
        "body": localized(item.body_json, locale),
        "seo": loads(item.seo_json, {}),
    }


@router.get("/cms/homepage")
async def homepage(db: DbSession, locale: str = "fa"):
    rows = (await db.scalars(select(HomepageSection).where(HomepageSection.is_visible.is_(True)).order_by(HomepageSection.sort_order))).all()
    return [
        {
            "key": item.key,
            "content": loads(item.content_json, {}),
            "images": loads(item.images_json, []),
        }
        for item in rows
    ]


@router.post("/contact")
async def contact(payload: ContactIn, db: DbSession):
    message = ContactMessage(**payload.model_dump())
    db.add(message)
    await db.flush()
    await emit(
        db, "ContactMessage", notify_admins=True, title="New contact message", body=payload.subject,
        data={"contact_id": message.id}, idempotency_key=f"contact:{message.id}",
    )
    return {"message": "Message received", "code": "ok"}
