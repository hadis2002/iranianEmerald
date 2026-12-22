from uuid import uuid4

import pytest
from sqlalchemy import func, select

from app.database import SessionLocal
from app.models import CollaborationArtifact, EmailOutbox, Ticket, UserPreference
from app.services.collaboration import artifact
from tests.conftest import auth_header


async def setup_room(client):
    email = uuid4().hex + "@example.com"
    registration = await client.post("/api/v1/auth/register", json={"email": email, "password": "PrivacyQaPass123!", "first_name": "QA", "last_name": "Privacy"})
    assert registration.status_code == 200, registration.text
    buyer = {"Authorization": "Bearer " + registration.json()["access_token"]}
    seller = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    created = await client.post("/api/v1/wholesale/requests", headers=buyer, json={"name": "QA privacy", "email": email, "phone": "1", "country": "IR", "city": "QA", "packaging_code": "bulk", "weight_g": 5000})
    assert created.status_code == 200, created.text
    opened = await client.post("/api/v1/negotiations/requests/wholesale/" + created.json()["id"], headers=buyer)
    assert opened.status_code == 200
    room = opened.json()
    room["buyer_id"] = registration.json()["user"]["id"]
    return buyer, seller, created.json(), room


async def original(db, room_id, user_id):
    from app.models import NegotiationRoom
    room = await db.get(NegotiationRoom, room_id)
    return await artifact(db, room, user_id, "transcript", "Original QA: 5 kg, 25 USD.\nمتن اصلی", "en", "human")


async def test_artifact_export_keeps_original_and_private_headers(client):
    buyer, seller, _, room = await setup_room(client)
    async with SessionLocal() as db:
        row = await original(db, room["id"], room["buyer_id"])
        await db.commit()
        artifact_id, content = row.id, row.content
    path = f"/api/v1/negotiations/{room['id']}/artifacts/{artifact_id}/export"
    for actor in (buyer, seller):
        result = await client.get(path, headers=actor)
        assert result.status_code == 200
        assert result.json()["content"] == content
        assert result.json()["version"] == 1
        assert "attachment" in result.headers["content-disposition"]
        assert "no-store" in result.headers["cache-control"]
        assert result.headers["x-content-type-options"] == "nosniff"
    _, _, _, other_room = await setup_room(client)
    assert (await client.get(path.replace(room["id"], other_room["id"]), headers=buyer)).status_code == 404
    assert (await client.get(path)).status_code == 401


@pytest.mark.parametrize("kind", ["copy", "correction", "erasure"])
async def test_data_request_is_private_idempotent_and_does_not_erase(client, kind):
    buyer, _, _, room = await setup_room(client)
    async with SessionLocal() as db:
        row = await original(db, room["id"], room["buyer_id"])
        artifact_id = row.id
        preference = await db.get(UserPreference, room["buyer_id"])
        if not preference:
            preference = UserPreference(user_id=room["buyer_id"])
            db.add(preference)
        preference.email_language = "fa"
        preference.email_language_source = "manual"
        await db.commit()
    body = {"revision": 0, "client_id": uuid4().hex, "kind": kind, "note": "QA private request; preserve the original record pending review", "locale": "tr"}
    path = f"/api/v1/negotiations/{room['id']}/data-requests"
    created = await client.post(path, headers=buyer, json=body)
    assert created.status_code == 200, created.text
    repeated = await client.post(path, headers=buyer, json=body)
    assert repeated.status_code == 200 and repeated.json()["id"] == created.json()["id"]
    changed = await client.post(path, headers=buyer, json={**body, "note": "Changed request with reused key"})
    assert changed.status_code == 409
    assert (await client.post(path, headers={**buyer, "Origin": "https://evil.example"}, json=body)).status_code == 403
    async with SessionLocal() as db:
        assert await db.scalar(select(func.count()).select_from(Ticket).where(Ticket.id == created.json()["id"])) == 1
        saved = await db.get(CollaborationArtifact, artifact_id)
        assert saved.content == "Original QA: 5 kg, 25 USD.\nمتن اصلی"
        outbox = (await db.scalars(select(EmailOutbox).where(EmailOutbox.event_type == "TicketCreated", EmailOutbox.user_id == room["buyer_id"]))).all()
        assert len(outbox) == 1 and outbox[0].language == "fa"
        assert body["note"] not in outbox[0].payload_json
    ticket = await client.get('/api/v1/tickets/' + created.json()["id"], headers=buyer)
    assert ticket.status_code == 200 and body["note"] in ticket.text


async def test_data_request_rolls_back_with_failed_outbox(client, monkeypatch):
    buyer, _, _, room = await setup_room(client)
    async def fail(*_args, **_kwargs):
        raise RuntimeError("Synthetic queue failure")
    monkeypatch.setattr("app.services.notify.enqueue", fail)
    path = f"/api/v1/negotiations/{room['id']}/data-requests"
    async with SessionLocal() as db:
        before = await db.scalar(select(func.count()).select_from(Ticket))
    with pytest.raises(RuntimeError, match="Synthetic queue failure"):
        await client.post(path, headers=buyer, json={"revision": 0, "client_id": uuid4().hex, "kind": "copy", "note": "QA rollback check"})
    async with SessionLocal() as db:
        assert await db.scalar(select(func.count()).select_from(Ticket)) == before
    assert (await client.get(f"/api/v1/negotiations/{room['id']}", headers=buyer)).json()["revision"] == 0
