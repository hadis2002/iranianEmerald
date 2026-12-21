"""Authenticated collaboration; access tokens never appear in socket URLs."""
import asyncio
from datetime import UTC, datetime

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    Query,
    Request,
    UploadFile,
    WebSocket,
    WebSocketDisconnect,
)
from fastapi.responses import Response
from pydantic import ValidationError
from sqlalchemy import select

from app.config import settings
from app.database import SessionLocal
from app.deps import AdminUser, CurrentUser, DbSession
from app.exceptions import AppError, ForbiddenError, NotFoundError, ValidationAppError
from app.models import NegotiationMessage, User
from app.schemas.negotiation import DecisionIn, MessageIn, OfferIn, PublishIn
from app.security import decode_token
from app.services import negotiation as svc
from app.services.documents import validate_file


async def same_origin(request: Request):
    if request.method in {"GET", "HEAD", "OPTIONS"}:
        return
    origin = request.headers.get("origin")
    if origin and origin not in settings.cors_origin_list:
        raise ForbiddenError()
    if not origin and not request.headers.get("authorization", "").startswith("Bearer "):
        raise ForbiddenError()


router = APIRouter(prefix="/negotiations", tags=["negotiations"], dependencies=[Depends(same_origin)])
socket_router = APIRouter()


@router.post("/requests/{kind}/{request_id}")
async def open_room(kind: str, request_id: str, db: DbSession, user: CurrentUser):
    item, room = await svc.room_for(db, kind, request_id, user)
    await db.commit()
    return await svc.snapshot(db, room, item)


@router.get("/{room_id}")
async def read_room(room_id: str, db: DbSession, user: CurrentUser, before: int = Query(default=0, ge=0)):
    item, room = await svc.access(db, room_id, user)
    return await svc.snapshot(db, room, item, before=before)


@router.get("/{room_id}/messages")
async def messages(room_id: str, db: DbSession, user: CurrentUser, before: int = Query(default=0, ge=0)):
    await svc.access(db, room_id, user)
    stmt = select(NegotiationMessage).where(NegotiationMessage.room_id == room_id)
    if before:
        stmt = stmt.where(NegotiationMessage.sequence < before)
    rows = (await db.scalars(stmt.order_by(NegotiationMessage.sequence.desc()).limit(51))).all()
    return {"items": [svc.message_out(row) for row in reversed(rows[:50])], "more": len(rows) > 50}


@router.post("/{room_id}/messages")
async def send(room_id: str, payload: MessageIn, db: DbSession, user: CurrentUser):
    _, room = await svc.access(db, room_id, user)
    row = await svc.add_message(db, room, payload, user)
    await db.commit()
    return svc.message_out(row)


@router.post("/{room_id}/files")
async def attach(room_id: str, db: DbSession, user: CurrentUser, file: UploadFile = File(),
                 revision: int = Form(), client_id: str = Form(), body: str = Form()):
    _, room = await svc.access(db, room_id, user)
    try:
        payload = MessageIn(revision=revision, client_id=client_id, body=body)
    except ValidationError as exc:
        raise ValidationAppError("Invalid attachment metadata") from exc
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    media = await asyncio.to_thread(validate_file, file.filename or "", content)
    name = (file.filename or "document").replace("\\", "/").split("/")[-1][:180]
    row = await svc.add_message(db, room, payload, user, content=content, file_name=name, media=media)
    await db.commit()
    return svc.message_out(row)


@router.get("/{room_id}/files/{message_id}")
async def download(room_id: str, message_id: str, db: DbSession, user: CurrentUser):
    await svc.access(db, room_id, user)
    row = await db.scalar(select(NegotiationMessage).where(
        NegotiationMessage.room_id == room_id, NegotiationMessage.id == message_id,
        NegotiationMessage.media.is_not(None)))
    if not row:
        raise NotFoundError()
    content = await db.scalar(select(NegotiationMessage.content).where(NegotiationMessage.id == row.id))
    return Response(content, media_type="application/octet-stream", headers={
        "Content-Disposition": f'attachment; filename="document.{row.media}"',
        "X-Content-Type-Options": "nosniff"})


@router.post("/{room_id}/offers")
async def propose(room_id: str, payload: OfferIn, db: DbSession, user: CurrentUser):
    item, room = await svc.access(db, room_id, user)
    await svc.propose(db, room, item, payload, user)
    await db.commit()
    return await svc.snapshot(db, room, item)


@router.post("/{room_id}/voice")
async def voice_join(room_id: str, db: DbSession, user: CurrentUser):
    from app.models import AuditLog
    from app.services.voice import join
    _, room = await svc.access(db, room_id, user)
    result = await join(room, user)
    db.add(AuditLog(actor_id=user.id, action="negotiation.voice_join", entity_type="negotiation", entity_id=room.id))
    await db.commit()
    return result


@router.post("/{room_id}/decisions")
async def decide(room_id: str, payload: DecisionIn, db: DbSession, user: CurrentUser):
    item, room = await svc.access(db, room_id, user)
    await svc.decide(db, room, payload, user)
    await db.commit()
    return await svc.snapshot(db, room, item)


@router.post("/{room_id}/proforma")
async def publish(room_id: str, payload: PublishIn, db: DbSession, user: AdminUser):
    from app.services.b2b_service import generate_proforma, serialize_proforma

    item, room = await svc.access(db, room_id, user)
    # Match the existing issuance lock order: parent request, then room.
    item = await svc.parent(db, room.kind, room.request_id, user, lock=True)
    await svc.change(db, room, payload.revision, user, "finalize", commercial=True)
    _, terms = await svc.agreed_terms(db, room)
    terms.reviewed = True
    invoice = await generate_proforma(db, item, terms, user.id, room.kind)
    room.finalized_at = datetime.now(UTC)
    await db.commit()
    return serialize_proforma(invoice)


@socket_router.websocket("/ws/negotiations/{room_id}")
async def watch_room(socket: WebSocket, room_id: str):
    if socket.headers.get("origin") not in settings.cors_origin_list:
        await socket.close(code=1008)
        return
    await socket.accept()
    try:
        frame = await asyncio.wait_for(socket.receive_json(), timeout=10)
        token = frame.get("token", "") if isinstance(frame, dict) else ""
        last = -1
        while True:
            claims = decode_token(token)
            if claims.get("type") != "access":
                raise ValueError()
            async with SessionLocal() as db:
                user = await db.get(User, claims.get("sub"))
                if not user or not user.is_active:
                    raise ValueError()
                _, room = await svc.access(db, room_id, user)
                # TTL presence contains no identity or IP and works across API workers.
                from app.utils.cache import cache_get, cache_set
                await cache_set(f"negotiation-presence:{room.id}:{svc.role(user)}","1",ttl=10)
                presence={side:bool(await cache_get(f"negotiation-presence:{room.id}:{side}")) for side in ('buyer','seller')}
                # Durable state works across API workers; missed updates replay via HTTP.
                if room.revision != last:
                    await socket.send_json({"revision": room.revision,"presence":presence})
                    last = room.revision
                else:
                    await socket.send_json({"heartbeat": True,"presence":presence})
            await asyncio.sleep(2)
    except (TimeoutError, AppError, ValueError, TypeError):
        await socket.close(code=1008)
    except (WebSocketDisconnect, RuntimeError):
        pass
