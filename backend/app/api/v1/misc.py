from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select

from app.config import settings
from app.deps import CurrentUser, DbSession
from app.exceptions import ForbiddenError, NotFoundError
from app.models import Notification, ProformaInvoice, Ticket, User
from app.security import decode_token
from app.services.b2b_service import serialize_proforma
from app.utils.helpers import loads
from app.services.locations import list_cities, list_countries, list_provinces, location_tree
from app.services.support_service import ensure_ticket_access
from app.ws.hub import hub

router = APIRouter(tags=["misc"])


@router.get("/locations")
async def locations(locale: str = "fa"):
    return location_tree(locale)


@router.get("/locations/countries")
async def location_countries(locale: str = "fa"):
    return {"countries": list_countries(locale)}


@router.get("/locations/provinces")
async def location_provinces(country: str, locale: str = "fa"):
    return {"provinces": list_provinces(country, locale)}


@router.get("/locations/cities")
async def location_cities(country: str, province: str, locale: str = "fa"):
    return {"cities": list_cities(country, province, locale)}


@router.get("/public-config")
async def public_config():
    return {
        "whatsapp_number": settings.whatsapp_number,
        "frontend_url": settings.frontend_url,
        "site_name": settings.app_name,
        "bank": {
            "name": settings.bank_name,
            "holder": settings.bank_holder,
            "card_number": settings.bank_card_number,
            "sheba": settings.bank_sheba,
        },
    }


def _owns_invoice(row: ProformaInvoice, user) -> bool:
    if user.role == "admin":
        return True
    if row.user_id and row.user_id == user.id:
        return True
    customer = loads(row.customer_json, {})
    email = str(customer.get("email") or "").lower()
    return bool(user.email and email == user.email.lower())


@router.get("/invoices")
async def my_invoices(db: DbSession, user: CurrentUser):
    rows = (await db.scalars(select(ProformaInvoice).order_by(ProformaInvoice.created_at.desc()).limit(200))).all()
    return [serialize_proforma(row) for row in rows if _owns_invoice(row, user)]


@router.get("/invoices/{invoice_id}")
async def invoice_detail(invoice_id: str, db: DbSession, user: CurrentUser):
    row = await db.scalar(select(ProformaInvoice).where(ProformaInvoice.id == invoice_id))
    if not row:
        raise NotFoundError("Invoice not found")
    if not _owns_invoice(row, user):
        raise ForbiddenError()
    return serialize_proforma(row)


@router.get("/notifications")
async def my_notifications(db: DbSession, user: CurrentUser):
    rows = (
        await db.scalars(select(Notification).where(Notification.user_id == user.id).order_by(Notification.created_at.desc()).limit(80))
    ).all()
    unread = sum(1 for row in rows if not row.is_read)
    return {
        "unread": unread,
        "items": [
            {
                "id": row.id,
                "type": row.type,
                "title": row.title,
                "body": row.body,
                "data": loads(row.data_json, {}),
                "is_read": row.is_read,
                "created_at": row.created_at.isoformat() if row.created_at else None,
            }
            for row in rows
        ],
    }


@router.post("/notifications/{note_id}/read")
async def read_notification(note_id: str, db: DbSession, user: CurrentUser):
    row = await db.scalar(select(Notification).where(Notification.id == note_id, Notification.user_id == user.id))
    if not row:
        raise NotFoundError("Notification not found")
    row.is_read = True
    await db.commit()
    return {"ok": True}


@router.post("/notifications/read-all")
async def read_all_notifications(db: DbSession, user: CurrentUser):
    rows = (await db.scalars(select(Notification).where(Notification.user_id == user.id, Notification.is_read.is_(False)))).all()
    for row in rows:
        row.is_read = True
    await db.commit()
    return {"ok": True}


@router.websocket("/ws/tickets/{ticket_id}")
async def ticket_socket(websocket: WebSocket, ticket_id: str):
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4401)
        return
    try:
        payload = decode_token(token)
        if payload.get("type") != "access":
            raise ValueError("bad token")
    except ValueError:
        await websocket.close(code=4401)
        return

    from app.database import SessionLocal

    inbox_key = None
    async with SessionLocal() as db:
        user = await db.scalar(select(User).where(User.id == payload.get("sub"), User.is_active.is_(True)))
        if not user:
            await websocket.close(code=4403)
            return
        if ticket_id == "inbox":
            inbox_key = "admin" if user.role == "admin" else user.id
        else:
            ticket = await db.scalar(select(Ticket).where(Ticket.id == ticket_id))
            if not ticket:
                await websocket.close(code=4403)
                return
            try:
                ensure_ticket_access(ticket, user)
            except Exception:
                await websocket.close(code=4403)
                return

    if inbox_key:
        await hub.connect_inbox(inbox_key, websocket)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            hub.disconnect_inbox(inbox_key, websocket)
        return

    await hub.connect(ticket_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        hub.disconnect(ticket_id, websocket)
