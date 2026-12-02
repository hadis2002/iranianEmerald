"""Central notification dispatcher: in-app records + email. Never blocks callers."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import Notification, User, UserRole
from app.notifications.email import EmailDeliveryError, send_email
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
) -> None:
    try:
        if user_id:
            await _create(db, user_id, event, title, body, data)
        if notify_admins:
            for admin_id in await _admin_ids(db):
                if admin_id != user_id:
                    await _create(db, admin_id, event, title, body, data)
        await db.commit()
    except Exception:
        log.exception("Failed to persist in-app notification for %s", event)
        try:
            await db.rollback()
        except Exception:
            pass

    subject = email_subject or title
    text = email_text or body

    if user_id and not user_phone:
        try:
            recipient = await db.scalar(select(User).where(User.id == user_id))
            if recipient:
                user_phone = recipient.phone if recipient.is_phone_verified else None
                user_email = user_email or (recipient.email if recipient.is_email_verified or recipient.google_sub else None)
        except Exception:
            log.exception("Failed to resolve notification recipient for event=%s", event)

    async def _deliver() -> None:
        try:
            if user_phone:
                await sms_service.send_text(user_phone, text)
            elif user_email:
                await send_email(user_email, subject, text)
            if notify_admins and settings.admin_notify_email and settings.admin_notify_email != user_email:
                await send_email(settings.admin_notify_email, subject, text)
        except EmailDeliveryError:
            log.error("Notification email failed for event=%s", event)
        except SmsDeliveryError:
            log.error("Notification SMS failed for event=%s", event)
        if telegram or notify_admins:
            await send_telegram(f"{subject}\n{text}")

    try:
        asyncio.get_running_loop().create_task(_deliver())
    except RuntimeError:
        await _deliver()
