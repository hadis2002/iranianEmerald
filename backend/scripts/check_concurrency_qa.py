"""Exercise real PostgreSQL CAS through the API; creates only marked QA records."""

import asyncio
import json
from collections import Counter
from uuid import uuid4

import httpx
from sqlalchemy import func, select
from sqlalchemy.engine import make_url

from app.config import settings
from app.database import SessionLocal
from app.models import AuditLog, NegotiationMessage, NegotiationRoom


async def main():
    url = make_url(settings.database_url)
    if settings.app_env != "test" or url.host != "db" or url.database != "qa":
        raise SystemExit("Refusing to exercise a non-QA database")
    async with httpx.AsyncClient(
        base_url="http://localhost:8000", timeout=30
    ) as client:
        response = await client.post(
            "/api/v1/auth/login",
            json={"email": "customer@damghan.com", "password": "CustomerPass123!"},
        )
        response.raise_for_status()
        headers = {"Authorization": "Bearer " + response.json()["access_token"]}
        created = await client.post(
            "/api/v1/wholesale/requests",
            headers=headers,
            json={
                "name": "QA concurrency",
                "email": "customer@damghan.com",
                "phone": "09120000000",
                "country": "IR",
                "city": "QA",
                "packaging_code": "bulk",
                "weight_g": 5000,
                "quantity": 1,
            },
        )
        created.raise_for_status()
        opened = await client.post(
            "/api/v1/negotiations/requests/wholesale/" + created.json()["id"],
            headers=headers,
        )
        opened.raise_for_status()
        room_id = opened.json()["id"]
        path = "/api/v1/negotiations/" + room_id + "/messages"
        bodies = [
            {
                "revision": 0,
                "client_id": uuid4().hex,
                "body": "QA concurrent message " + str(index),
            }
            for index in range(8)
        ]
        results = await asyncio.gather(
            *(client.post(path, headers=headers, json=body) for body in bodies)
        )
        statuses = Counter(result.status_code for result in results)
        assert statuses == {200: 1, 409: 7}, dict(statuses)
        winner = next(
            index for index, result in enumerate(results) if result.status_code == 200
        )
        original = results[winner].json()
        retries = await asyncio.gather(
            *(client.post(path, headers=headers, json=bodies[winner]) for _ in range(3))
        )
        assert all(
            result.status_code == 200 and result.json()["id"] == original["id"]
            for result in retries
        )
        async with SessionLocal() as db:
            room = await db.get(NegotiationRoom, room_id)
            messages = await db.scalar(
                select(func.count())
                .select_from(NegotiationMessage)
                .where(NegotiationMessage.room_id == room_id)
            )
            audits = await db.scalar(
                select(func.count())
                .select_from(AuditLog)
                .where(
                    AuditLog.entity_id == room_id,
                    AuditLog.action == "negotiation.message",
                )
            )
            assert room.revision == 1 and messages == 1 and audits == 1, (
                room.revision,
                messages,
                audits,
            )
        print(
            json.dumps(
                {
                    "database": "isolated PostgreSQL QA",
                    "parallel_writes": 8,
                    "accepted": 1,
                    "stale_conflicts": 7,
                    "idempotent_retries": 3,
                    "persisted_messages": messages,
                    "revision": room.revision,
                    "audit_entries": audits,
                    "result": "passed",
                }
            )
        )


if __name__ == "__main__":
    asyncio.run(main())
