"""Durable PostgreSQL-backed transactional email outbox."""
from __future__ import annotations

import hashlib
import logging
import re
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import EmailOutbox
from app.utils.helpers import dumps, loads

log = logging.getLogger(__name__)
UTC = timezone.utc
ALLOWED_STATUSES = {"pending", "processing", "retrying", "sent", "dead", "expired"}


def stable_key(event: str, recipient: str, data: dict[str, Any] | None, explicit: str | None = None) -> str:
    """Return a stable key for one business event and recipient.

    An explicit key identifies the business event, not every mailbox it is
    delivered to. The recipient is therefore always part of the hash so the
    customer copy and the admin copy of the same event cannot suppress each
    other through the unique constraint.
    """
    business = explicit or f"{event}|{dumps(data or {})}"
    raw = f"{business}|{recipient.strip().lower()}"
    return hashlib.sha256(raw.encode()).hexdigest()


def sanitize_error(exc: Exception) -> str:
    value = f"{type(exc).__name__}: {exc}"
    value = re.sub(r"[\w.+-]+@[\w.-]+", "[email]", value)
    value = re.sub(r"(?i)(api[_ -]?key|password|token|secret)\s*[:=]\s*\S+", r"\1=[redacted]", value)
    return value[:500]


async def enqueue(
    db: AsyncSession, *, event: str, recipient: str, user_id: str | None, language: str,
    data: dict[str, Any] | None, idempotency_key: str | None = None, priority: int = 100,
    expires_at: datetime | None = None,
) -> EmailOutbox | None:
    row = EmailOutbox(
        event_type=event, recipient=recipient.strip().lower(), user_id=user_id,
        language=language if language in {"fa", "en"} else "en", template_key=event,
        payload_json=dumps(data or {}), status="pending", priority=priority,
        max_attempts=settings.email_outbox_max_attempts, next_attempt_at=datetime.now(UTC),
        idempotency_key=stable_key(event, recipient, data, idempotency_key), expires_at=expires_at,
    )
    try:
        async with db.begin_nested():
            db.add(row)
            await db.flush()
        return row
    except IntegrityError:
        log.info("Duplicate email outbox event suppressed event=%s", event)
        return None


def retry_delay(attempt_count: int) -> timedelta:
    values = [int(item.strip()) for item in settings.email_outbox_retry_seconds.split(",") if item.strip().isdigit()] or [60, 300, 900, 3600, 21600]
    base = values[min(max(attempt_count - 1, 0), len(values) - 1)]
    jitter = int(hashlib.sha256(str(attempt_count).encode()).hexdigest()[:4], 16) % max(1, base // 5)
    return timedelta(seconds=base + jitter)
