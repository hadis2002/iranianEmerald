"""Central notification dispatcher: in-app records + email. Never blocks callers."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import Notification, User, UserRole
from app.notifications.language import resolve_user_language
from app.notifications.outbox import enqueue
from app.notifications.sms import SmsDeliveryError, sms_service
from app.notifications.telegram import send_telegram
from app.utils.helpers import dumps

log = logging.getLogger(__name__)


async def _admin_ids(db: AsyncSession) -> list[str]:
    rows = (await db.scalars(select(User.id).where(User.role == UserRole.ADMIN.value, User.is_active.is_(True)))).all()
    return [str(item) for item in rows]


async def _create(db: AsyncSession, user_id: str | None, event: str, title: str, body: str, data: dict[str, Any] | None = None) -> None:
    if not user_id:
        return
    db.add(
        Notification(
            user_id=user_id,
            type=event,
            title=title,
            body=body,
            data_json=dumps(data or {}),
        )
    )


async def emit(
    db: AsyncSession,
    event: str,
    *,
    user_id: str | None = None,
    user_email: str | None = None,
    user_phone: str | None = None,
    title: str,
    body: str,
    email_subject: str | None = None,
    email_text: str | None = None,
    notify_admins: bool = False,
    telegram: bool = False,
    data: dict[str, Any] | None = None,
    idempotency_key: str | None = None,
    defer_commit: bool = False,
) -> None:
    subject = email_subject or title
    text = email_text or body

    recipient = None
    if user_id and (not user_phone or not settings.sms_enabled):
        try:
            recipient = await db.scalar(select(User).where(User.id == user_id))
            if recipient:
                user_phone = recipient.phone if recipient.is_phone_verified else None
                user_email = user_email or (recipient.email if recipient.is_email_verified or recipient.google_sub else None)
        except Exception:
            log.exception("Failed to resolve notification recipient for event=%s", event)

    try:
        if user_id:
            await _create(db, user_id, event, title, body, data)
        if notify_admins:
            for admin_id in await _admin_ids(db):
                if admin_id != user_id:
                    await _create(db, admin_id, event, title, body, data)
        if user_email and not (user_phone and settings.sms_enabled):
            language = await resolve_user_language(db, recipient)
            await enqueue(
                db, event=event, recipient=user_email, user_id=user_id, language=language,
                data=data, idempotency_key=idempotency_key,
            )
        if notify_admins and settings.admin_notify_email and settings.admin_notify_email != user_email:
            admin_recipient = await db.scalar(select(User).where(User.email == settings.admin_notify_email.lower()))
            admin_language = await resolve_user_language(db, admin_recipient)
            await enqueue(
                db, event=event, recipient=settings.admin_notify_email,
                user_id=admin_recipient.id if admin_recipient else None,
                language=admin_language, data=data,
                idempotency_key=(
                    f"admin:{idempotency_key}" if idempotency_key
                    else f"admin:{event}:{settings.admin_notify_email}:{dumps(data or {})}"
                ),
            )
        if not defer_commit:
            await db.commit()
    except Exception:
        log.exception("Failed to persist notification/outbox for %s", event)
        await db.rollback()
        raise

    async def _deliver_non_email() -> None:
        try:
            if settings.sms_enabled and user_phone:
                await sms_service.send_text(user_phone, text)
        except SmsDeliveryError:
            log.error("Notification SMS failed for event=%s", event)
        if telegram or notify_admins:
            await send_telegram(f"{subject}\n{text}")

    # A multipart checkout stages both events on its request-scoped session.
    # No external effects should happen until its receipt is committed.
    db.info.setdefault("deferred_notifications", []).append(_deliver_non_email)
    if not defer_commit:
        await deliver_deferred_notifications(db)


async def deliver_deferred_notifications(db: AsyncSession) -> None:
    """Flush existing non-email channels only after the caller commits its transaction."""
    for deliver in db.info.pop("deferred_notifications", []):
        if settings.app_env == "test":
            await deliver()
        else:
            asyncio.get_running_loop().create_task(deliver())
