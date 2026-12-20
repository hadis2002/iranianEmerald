import asyncio
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.database import SessionLocal, init_db
from app.models import EmailOutbox
from app.config import settings
from app.notifications.outbox import enqueue, stable_key
from app.notifications.worker import claim_batch, process_one
from app.services.notify import emit


async def claim_message(message_id):
    # Other API tests may have enqueued more than one batch before this test.
    seen = set()
    while batch := await claim_batch():
        assert len(batch) <= settings.email_outbox_batch_size
        for row_id, token in batch:
            assert row_id not in seen
            seen.add(row_id)
            if row_id == message_id:
                return row_id, token
    pytest.fail("Queued email was not claimed")


@pytest.mark.anyio
async def test_outbox_is_durable_idempotent_and_preserves_language(monkeypatch):
    await init_db()
    async with SessionLocal() as db:
        first = await enqueue(db, event="OrderCreated", recipient="buyer@example.com", user_id=None, language="fa", data={"order": "IR-1"})
        duplicate = await enqueue(db, event="OrderCreated", recipient="buyer@example.com", user_id=None, language="fa", data={"order": "IR-1"})
        await db.commit()
        assert first is not None and duplicate is None
    async def accepted(*_args, **_kwargs): return True, "qa-message-id"
    monkeypatch.setattr("app.notifications.worker.email_service.send_with_receipt", accepted)
    match = await claim_message(first.id)
    await process_one(*match)
    async with SessionLocal() as db:
        row = await db.get(EmailOutbox, first.id)
        assert row.status == "sent" and row.language == "fa" and row.attempt_count == 1
        assert row.provider_message_id == "qa-message-id"


@pytest.mark.anyio
async def test_outbox_temporary_failure_retries_without_changing_language(monkeypatch):
    await init_db()
    async with SessionLocal() as db:
        row = await enqueue(db, event="OrderCreated", recipient="retry@example.com", user_id=None, language="en", data={"order": "IR-2"}, idempotency_key="retry-case")
        await db.commit()
    async def failed(*_args, **_kwargs): raise TimeoutError("provider timeout")
    monkeypatch.setattr("app.notifications.worker.email_service.send_with_receipt", failed)
    match = await claim_message(row.id)
    await process_one(*match)
    async with SessionLocal() as db:
        saved = await db.get(EmailOutbox, row.id)
        assert saved.status == "retrying" and saved.attempt_count == 1 and saved.language == "en"
        assert "provider timeout" in saved.last_error


@pytest.mark.anyio
async def test_worker_sends_batch_sequentially_without_parallel_smtp_bursts(monkeypatch):
    import app.notifications.worker as worker

    active = peak = 0

    async def fake_process_one(_row_id, _token):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.01)
        active -= 1

    monkeypatch.setattr(worker, "process_one", fake_process_one)
    await worker.process_batch([("a", "1"), ("b", "2"), ("c", "3")])
    assert peak == 1


@pytest.mark.anyio
async def test_retry_exhaustion_stops_after_max_attempts(monkeypatch):
    await init_db()
    monkeypatch.setattr(settings, "email_outbox_max_attempts", 1)
    async with SessionLocal() as db:
        row = await enqueue(
            db, event="OrderCreated", recipient="dead@example.com", user_id=None, language="en",
            data={"order": "IR-DEAD"}, idempotency_key="dead-case",
        )
        await db.commit()
    async def failed(*_args, **_kwargs): raise TimeoutError("provider timeout")
    monkeypatch.setattr("app.notifications.worker.email_service.send_with_receipt", failed)
    match = await claim_message(row.id)
    await process_one(*match)
    async with SessionLocal() as db:
        saved = await db.get(EmailOutbox, row.id)
        assert saved.status == "dead" and saved.attempt_count == 1


def test_explicit_business_key_is_scoped_per_recipient():
    customer = stable_key("OrderCreated", "buyer@example.com", {}, "order:123")
    admin = stable_key("OrderCreated", "admin@example.com", {}, "admin:order:123")
    assert customer != admin
    assert customer == stable_key("OrderCreated", "BUYER@example.com", {}, "order:123")


@pytest.mark.anyio
async def test_distinct_business_events_with_same_payload_are_not_collapsed(client):
    admin = settings.admin_notify_email
    await init_db()
    async with SessionLocal() as db:
        for contact_id in ("contact-1", "contact-2"):
            await emit(
                db, "ContactMessage", notify_admins=True, title="New contact message",
                body="same subject", data={"contact_id": contact_id},
                idempotency_key=f"contact:{contact_id}",
            )
        # Replaying one business event must still be suppressed.
        await emit(
            db, "ContactMessage", notify_admins=True, title="New contact message",
            body="same subject", data={"contact_id": "contact-1"},
            idempotency_key="contact:contact-1",
        )
    async with SessionLocal() as db:
        rows = (await db.scalars(select(EmailOutbox).where(EmailOutbox.recipient == admin))).all()
        contacts = [row for row in rows if "contact-1" in row.payload_json or "contact-2" in row.payload_json]
        assert len(contacts) == 2


async def test_expired_outbox_email_is_never_sent(monkeypatch):
    await init_db()
    async with SessionLocal() as db:
        row = await enqueue(
            db, event="OrderCreated", recipient="expired@example.com", user_id=None, language="en",
            data={"order": "IR-3"}, idempotency_key="expired-case",
            expires_at=datetime.now(timezone.utc) - timedelta(seconds=1),
        )
        await db.commit()
    async def must_not_send(*_args, **_kwargs): raise AssertionError("expired email was sent")
    monkeypatch.setattr("app.notifications.worker.email_service.send_with_receipt", must_not_send)
    match = await claim_message(row.id)
    await process_one(*match)
    async with SessionLocal() as db:
        assert (await db.get(EmailOutbox, row.id)).status == "expired"


async def test_disabled_sms_keeps_email_for_buyer_with_phone(client, monkeypatch):
    monkeypatch.setattr(settings, "sms_enabled", False)
    async def forbidden(*args, **kwargs):
        pytest.fail("SMS disabled")
    monkeypatch.setattr("app.services.notify.sms_service.send_text", forbidden)
    async with SessionLocal() as db:
        await emit(db, "OrderCreated", user_email="both@example.com", user_phone="+10000000000",
                   title="Order", body="Created", data={"order": "QA-BOTH"})
        queued = await db.scalar(select(EmailOutbox).where(EmailOutbox.recipient == "both@example.com"))
        assert queued and queued.status == "pending"
