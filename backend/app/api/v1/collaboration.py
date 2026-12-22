"""Private consent and asynchronous processing. Provider calls never run in API requests."""

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse, Response
from pydantic import ValidationError
from sqlalchemy import select

from app.api.v1.negotiation import same_origin
from app.config import settings
from app.deps import CurrentUser, DbSession
from app.exceptions import (
    BadRequestError,
    NotFoundError,
    ServiceUnavailableError,
    ValidationAppError,
)
from app.models import CollaborationArtifact, CollaborationAudio, CollaborationJob
from app.services import collaboration as svc
from app.services.collaboration_privacy import DataRequestIn, request_review
from app.services.negotiation import access, change
from app.utils.helpers import dumps

router = APIRouter(
    prefix="/negotiations", tags=["collaboration"], dependencies=[Depends(same_origin)]
)


@router.get("/{room_id}/collaboration")
async def history(
    room_id: str, db: DbSession, user: CurrentUser, page: int = Query(default=1, ge=1)
):
    _, room = await access(db, room_id, user)
    rows = (
        await db.scalars(
            select(CollaborationArtifact)
            .where(
                CollaborationArtifact.room_id == room_id,
                CollaborationArtifact.kind != "source",
            )
            .order_by(
                CollaborationArtifact.created_at.desc(), CollaborationArtifact.id.desc()
            )
            .offset((page - 1) * 20)
            .limit(21)
        )
    ).all()
    jobs = (
        await db.scalars(
            select(CollaborationJob)
            .where(CollaborationJob.room_id == room_id)
            .order_by(CollaborationJob.created_at.desc())
            .limit(20)
        )
    ).all()
    await db.refresh(room, ["revision"])
    audio_ids = [job.audio_id for job in jobs if job.audio_id]
    audio_media = dict((await db.execute(select(CollaborationAudio.id, CollaborationAudio.media).where(CollaborationAudio.id.in_(audio_ids)))).all()) if audio_ids else {}
    return {
        "revision": room.revision,
        "consents": await svc.consents(db, room_id),
        "artifacts": [svc.artifact_out(row) for row in rows[:20]],
        "more": len(rows) > 20,
        "jobs": [
            {
                "id": job.id,
                "kind": job.kind,
                "status": job.status,
                "error_code": job.error_code,
                "result_id": job.result_id,
                "audio_id": job.audio_id,
                "audio_media": audio_media.get(job.audio_id),
            }
            for job in jobs
        ],
    }


@router.post("/{room_id}/consent")
async def consent(
    room_id: str, payload: svc.ConsentIn, db: DbSession, user: CurrentUser
):
    _, room = await access(db, room_id, user)
    await svc.set_consent(db, room, user, payload)
    await db.commit()
    return await svc.consents(db, room.id)


def ready():
    if not settings.ai_enabled:
        raise ServiceUnavailableError("Local processing is disabled")


async def queue(
    db, room, user, kind, language, consent, *, source_id=None, audio_id=None
):
    row = CollaborationJob(
        room_id=room.id,
        author_id=user.id,
        kind=kind,
        language=language,
        source_id=source_id,
        audio_id=audio_id,
        consent_json=dumps(consent),
    )
    db.add(row)
    await db.flush()
    await db.commit()
    # PostgreSQL is the durable queue of record; Redis is a wake-up hint only.
    from redis.exceptions import RedisError

    from app.utils.cache import get_redis

    try:
        redis = await get_redis()
        if redis:
            await redis.lpush("collaboration:pending", row.id)
    except RedisError:
        pass  # The worker polls durable queued jobs if the hint is unavailable.
    return {"id": row.id, "status": row.status}


@router.post("/{room_id}/jobs")
async def submit(room_id: str, payload: svc.JobIn, db: DbSession, user: CurrentUser):
    ready()
    _, room = await access(db, room_id, user)
    consent = await svc.require_consent(db, room.id)
    await change(db, room, payload.revision, user, "ai_queue")
    source = await svc.artifact(
        db, room, user.id, "source", payload.source_text, payload.language, "human"
    )
    return await queue(
        db, room, user, payload.kind, payload.language, consent, source_id=source.id
    )


@router.post("/{room_id}/audio")
async def audio(
    room_id: str,
    db: DbSession,
    user: CurrentUser,
    revision: int = Form(),
    language: str = Form(default="auto"),
    file: UploadFile = File(),
):
    ready()
    _, room = await access(db, room_id, user)
    consent = await svc.require_consent(db, room.id, recording=True)
    try:
        # Reuse the same revision/language validation as other processing requests.
        payload = svc.JobIn(
            revision=revision, kind="summary", source_text="audio", language=language
        )
    except ValidationError as exc:
        raise ValidationAppError("Invalid audio metadata") from exc
    data = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if not data or len(data) > settings.max_upload_mb * 1024 * 1024:
        raise BadRequestError("Invalid audio size")
    media = (
        "webm"
        if data.startswith(b"\x1aE\xdf\xa3")
        else "ogg"
        if data.startswith(b"OggS")
        else "wav"
        if data.startswith(b"RIFF") and data[8:12] == b"WAVE"
        else "mp4"
        if len(data) >= 12 and data[4:8] == b"ftyp" and data[8:12] in {b"M4A ", b"isom", b"iso2", b"mp41", b"mp42"}
        else None
    )
    if not media:
        raise BadRequestError("Unsupported audio format")
    # Full decoding, duration validation, VAD and transcription happen in the isolated worker.
    await change(db, room, payload.revision, user, "audio_queue")
    row = CollaborationAudio(
        room_id=room.id, author_id=user.id, media=media, content=data
    )
    db.add(row)
    await db.flush()
    return await queue(db, room, user, "transcript", language, consent, audio_id=row.id)


@router.post("/{room_id}/artifacts")
async def edit(room_id: str, payload: svc.EditIn, db: DbSession, user: CurrentUser):
    _, room = await access(db, room_id, user)
    row = await svc.edit(db, room, user, payload)
    await db.commit()
    return svc.artifact_out(row)


@router.get("/{room_id}/artifacts/{artifact_id}")
async def read_artifact(
    room_id: str, artifact_id: str, db: DbSession, user: CurrentUser
):
    await access(db, room_id, user)
    row = await db.get(CollaborationArtifact, artifact_id)
    if not row or row.room_id != room_id:
        raise NotFoundError()
    return svc.artifact_out(row)


@router.get("/{room_id}/artifacts/{artifact_id}/export")
async def export_artifact(room_id: str, artifact_id: str, db: DbSession, user: CurrentUser):
    await access(db, room_id, user)
    row = await db.get(CollaborationArtifact, artifact_id)
    if not row or row.room_id != room_id:
        raise NotFoundError()
    return JSONResponse(jsonable_encoder(svc.artifact_out(row)), headers={
        "Content-Disposition": f'attachment; filename="artifact-v{row.version}.json"',
        "Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff",
    })


@router.post("/{room_id}/data-requests")
async def data_request(room_id: str, payload: DataRequestIn, db: DbSession, user: CurrentUser):
    _, room = await access(db, room_id, user)
    return await request_review(db, room, user, payload)


@router.get("/{room_id}/audio/{audio_id}")
async def read_audio(room_id: str, audio_id: str, db: DbSession, user: CurrentUser):
    await access(db, room_id, user)
    row = await db.get(CollaborationAudio, audio_id)
    valid = await db.scalar(
        select(CollaborationJob.id).where(
            CollaborationJob.audio_id == audio_id,
            CollaborationJob.room_id == room_id,
            CollaborationJob.status == "succeeded",
        )
    )
    if not row or row.room_id != room_id or not valid:
        raise NotFoundError()
    data = await db.scalar(
        select(CollaborationAudio.content).where(CollaborationAudio.id == row.id)
    )
    return Response(
        data,
        media_type="audio/" + row.media,
        headers={
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store",
            "Content-Disposition": f'attachment; filename="voice.{row.media}"',
        },
    )
