"""Real speech pipeline against isolated QA only. Never sends external mail or payments."""

import asyncio
import json
import time
from pathlib import Path

import httpx

from app.config import settings
from app.database import engine


async def main():
    if (
        settings.app_env != "test"
        or engine.url.host != "db"
        or engine.url.database != "qa"
    ):
        raise RuntimeError("Only the disposable Compose QA database is accepted")
    async with httpx.AsyncClient(
        base_url="http://api:8000/api/v1", timeout=15
    ) as client:

        async def token(email, password):
            row = await client.post(
                "/auth/login", json={"email": email, "password": password}
            )
            row.raise_for_status()
            return {"Authorization": "Bearer " + row.json()["access_token"]}

        buyer = await token("customer@damghan.com", "CustomerPass123!")
        seller = await token("admin@damghan.com", "AdminPass123!")
        request = await client.post(
            "/wholesale/requests",
            headers=buyer,
            json={
                "name": "Isolated speech QA",
                "email": "customer@damghan.com",
                "phone": "1",
                "country": "IR",
                "city": "QA",
                "packaging_code": "bulk",
                "weight_g": 5000,
                "quantity": 1,
            },
        )
        request.raise_for_status()
        room = await client.post(
            "/negotiations/requests/wholesale/" + request.json()["id"], headers=buyer
        )
        room.raise_for_status()
        base = "/negotiations/" + room.json()["id"]
        for revision, actor in enumerate((buyer, seller)):
            response = await client.post(
                base + "/consent",
                headers=actor,
                json={"revision": revision, "processing": True, "recording": True},
            )
            response.raise_for_status()
        start = time.monotonic()
        queued = await client.post(
            base + "/audio",
            headers=buyer,
            data={"revision": 2, "language": "auto"},
            files={
                "file": (
                    "synthetic.wav",
                    Path("/evidence/voice21-synthetic.wav").read_bytes(),
                    "audio/wav",
                )
            },
        )
        queued.raise_for_status()
        job_id = queued.json()["id"]
        for _ in range(120):
            response = await client.get(base + "/collaboration", headers=buyer)
            response.raise_for_status()
            data = response.json()
            job = next(j for j in data["jobs"] if j["id"] == job_id)
            if job["status"] == "failed":
                raise AssertionError(job["error_code"])
            if job["status"] == "succeeded":
                result = next(
                    row for row in data["artifacts"] if row["id"] == job["result_id"]
                )
                original = json.loads(result["content"])
                assert (
                    original["language"] == "en" and "Istanbul" in original["content"]
                )
                audio = await client.get(
                    base + "/audio/" + job["audio_id"], headers=seller
                )
                audio.raise_for_status()
                assert (
                    audio.content
                    == Path("/evidence/voice21-synthetic.wav").read_bytes()
                )
                state = (await client.get(base, headers=buyer)).json()
                edited = await client.post(
                    base + "/artifacts",
                    headers=buyer,
                    json={
                        "revision": state["revision"],
                        "source_id": result["id"],
                        "content": original["content"].replace("backlava", "baklava"),
                        "language": "en",
                    },
                )
                edited.raise_for_status()
                assert edited.json()["version"] == result["version"] + 1
                preserved = (
                    await client.get(base + "/artifacts/" + result["id"], headers=buyer)
                ).json()
                assert preserved["content"] == result["content"]
                print(
                    json.dumps(
                        {
                            "room_id": room.json()["id"],
                            "seconds": round(time.monotonic() - start, 2),
                            "language": original["language"],
                            "transcript": original["content"],
                            "audio_preserved": True,
                            "human_edit_version": edited.json()["version"],
                            "original_preserved": True,
                        },
                        ensure_ascii=False,
                    )
                )
                return
            await asyncio.sleep(2)
        raise TimeoutError("Speech job did not finish in the isolated QA time budget")


if __name__ == "__main__":
    asyncio.run(main())
