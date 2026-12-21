from __future__ import annotations

import asyncio
import logging
import os
import secrets
import signal
import socket
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, or_, select

from app.config import settings
from app.database import SessionLocal, init_db
from app.models import EmailOutbox
from app.notifications.email import EmailDeliveryError, email_service
from app.notifications.geoip import ensure_current_database
from app.notifications.outbox import retry_delay, sanitize_error
from app.notifications.registry import render_event_email
from app.utils.helpers import loads

log = logging.getLogger(__name__)
stop = asyncio.Event()
worker_id = f"{socket.gethostname()}:{os.getpid()}"


def _utc(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


async def claim_batch() -> list[tuple[str, str]]:
    now = datetime.now(UTC)
    lease_until = now + timedelta(seconds=settings.email_outbox_lease_seconds)
    async with SessionLocal() as db:
        stmt = select(EmailOutbox).where(
            EmailOutbox.status.in_(["pending", "retrying", "processing"]),
            EmailOutbox.next_attempt_at <= now,
            or_(EmailOutbox.locked_until.is_(None), EmailOutbox.locked_until < now),
        ).order_by(EmailOutbox.priority.asc(), EmailOutbox.created_at.asc()).limit(settings.email_outbox_batch_size)
        if db.bind and db.bind.dialect.name == "postgresql":
            stmt = stmt.with_for_update(skip_locked=True)
        rows = (await db.scalars(stmt)).all()
        claimed: list[tuple[str, str]] = []
        for row in rows:
            token = secrets.token_hex(16)
            row.status, row.locked_by, row.lock_token, row.locked_until = "processing", worker_id, token, lease_until
            claimed.append((row.id, token))
        await db.commit()
        return claimed


async def process_one(row_id: str, token: str) -> None:
    async with SessionLocal() as db:
        row = await db.get(EmailOutbox, row_id)
        if not row or row.status != "processing" or row.lock_token != token:
            return
        now = datetime.now(UTC)
        if row.expires_at and _utc(row.expires_at) <= now:
            row.status, row.lock_token, row.locked_until, row.locked_by = "expired", None, None, None
            await db.commit()
            return
        event, recipient, language, payload = row.event_type, row.recipient, row.language, loads(row.payload_json, {})
    try:
        subject, text, html = render_event_email(event, language, payload)
        accepted, provider_message_id = await email_service.send_with_receipt(recipient, subject, text, html)
        if not accepted:
            raise EmailDeliveryError("Email provider is not configured")
    except Exception as exc:  # noqa: BLE001 - Persist retry and dead-letter state even for unexpected provider failures.
        async with SessionLocal() as db:
            row = await db.get(EmailOutbox, row_id)
            if not row or row.lock_token != token:
                return
            row.attempt_count += 1
            row.last_attempt_at = datetime.now(UTC)
            row.last_error = sanitize_error(exc)
            permanent = "Invalid recipient" in str(exc) or "Invalid email header" in str(exc)
            if permanent or row.attempt_count >= row.max_attempts:
                row.status = "dead"
            else:
                row.status = "retrying"
                row.next_attempt_at = datetime.now(UTC) + retry_delay(row.attempt_count)
            row.locked_by = row.lock_token = row.locked_until = None
            await db.commit()
        return
    async with SessionLocal() as db:
        row = await db.get(EmailOutbox, row_id)
        if not row or row.lock_token != token:
            return
        row.status, row.sent_at, row.last_attempt_at = "sent", datetime.now(UTC), datetime.now(UTC)
        row.provider_message_id = provider_message_id
        row.attempt_count += 1
        row.last_error = None
        row.locked_by = row.lock_token = row.locked_until = None
        await db.commit()


async def process_batch(claimed: list[tuple[str, str]]) -> None:
    """Send claimed rows one at a time.

    Gmail and most shared SMTP accounts throttle or distrust bursts of parallel
    authenticated sessions. Sequential delivery keeps a batch from opening up to
    ``email_outbox_batch_size`` simultaneous connections.
    """
    for row_id, token in claimed:
        if stop.is_set():
            break
        await process_one(row_id, token)


async def run() -> None:
    if settings.app_env != "production":
        await init_db()
    await ensure_current_database()
    last_geo_check = datetime.now(UTC)
    last_cleanup = datetime.now(UTC)
    while not stop.is_set():
        now = datetime.now(UTC)
        if now - last_geo_check >= timedelta(hours=1):
            await ensure_current_database()
            last_geo_check = now
        if now - last_cleanup >= timedelta(hours=24):
            cutoff = now - timedelta(days=settings.email_outbox_sent_retention_days)
            async with SessionLocal() as db:
                await db.execute(delete(EmailOutbox).where(EmailOutbox.status == "sent", EmailOutbox.sent_at < cutoff))
                await db.commit()
            last_cleanup = now
        claimed = await claim_batch()
        if claimed:
            await process_batch(claimed)
        try:
            await asyncio.wait_for(stop.wait(), timeout=settings.email_outbox_poll_seconds)
        except TimeoutError:
            pass


def shutdown(*_args) -> None:
    stop.set()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)
    asyncio.run(run())
