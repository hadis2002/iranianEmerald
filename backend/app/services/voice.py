"""Short-lived microphone-only grants for an independently hosted SFU."""

from datetime import UTC, datetime, timedelta
from urllib.parse import urlparse

import httpx
import jwt

from app.config import settings
from app.exceptions import ServiceUnavailableError
from app.utils.helpers import dumps


def configured():
    public = urlparse(settings.livekit_public_url)
    internal = urlparse(settings.livekit_internal_url)
    return bool(
        settings.voice_enabled
        and settings.livekit_api_key
        and len(settings.livekit_api_secret) >= 32
        and public.scheme
        in ({"wss"} if settings.app_env == "production" else {"ws", "wss"})
        and public.hostname
        and internal.scheme in {"http", "https"}
        and internal.hostname
    )


def signed(grants, identity=None, participant_role=None):
    now = datetime.now(UTC)
    data = {
        "iss": settings.livekit_api_key,
        "nbf": now - timedelta(seconds=5),
        "exp": now + timedelta(minutes=5),
        "video": grants,
    }
    if identity:
        data["sub"] = identity
    if participant_role in {"buyer", "seller"}:
        data["metadata"] = dumps({"role": participant_role})
    return jwt.encode(data, settings.livekit_api_secret, algorithm="HS256")


async def join(room, user):
    if not configured():
        raise ServiceUnavailableError("Voice is not configured")
    name = "neg-" + room.id
    # No automatic recording or external cloud service. The browser requests microphone consent.
    try:
        async with httpx.AsyncClient(timeout=5, trust_env=False) as client:
            response = await client.post(
                settings.livekit_internal_url.rstrip("/")
                + "/twirp/livekit.RoomService/CreateRoom",
                json={
                    "name": name,
                    "max_participants": 2,
                    "empty_timeout": 300,
                    "departure_timeout": 20,
                },
                headers={"Authorization": "Bearer " + signed({"roomCreate": True})},
            )
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise ServiceUnavailableError("Voice is temporarily unavailable") from exc
    return {
        "url": settings.livekit_public_url,
        "token": signed(
            {
                "room": name,
                "roomJoin": True,
                "canPublish": True,
                "canSubscribe": True,
                "canPublishData": False,
                "canPublishSources": ["microphone"],
                "canUpdateOwnMetadata": False,
            },
            user.id,
            "seller" if getattr(user, "role", "customer") == "admin" else "buyer",
        ),
    }
