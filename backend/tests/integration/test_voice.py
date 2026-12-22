from types import SimpleNamespace

import httpx
import jwt
import pytest
import respx

from app.config import settings
from app.exceptions import ServiceUnavailableError
from app.services.voice import configured, join
from app.utils.helpers import loads


async def test_voice_grants_and_outage(monkeypatch):
    monkeypatch.setattr(settings, "voice_enabled", True)
    monkeypatch.setattr(settings, "livekit_api_key", "qa-api")
    monkeypatch.setattr(settings, "livekit_api_secret", "qa-only-" * 8)
    monkeypatch.setattr(settings, "livekit_public_url", "ws://localhost:17821")
    monkeypatch.setattr(settings, "livekit_internal_url", "http://livekit:7880")
    room, user = (
        SimpleNamespace(id="private-room"),
        SimpleNamespace(id="opaque-user-id"),
    )
    with respx.mock() as mock:
        route = mock.post(
            "http://livekit:7880/twirp/livekit.RoomService/CreateRoom"
        ).mock(return_value=httpx.Response(200, json={"name": "neg-private-room"}))
        result = await join(room, user)
        claims = jwt.decode(
            result["token"], settings.livekit_api_secret, algorithms=["HS256"]
        )
        assert (
            claims["sub"] == user.id and claims["video"]["room"] == "neg-private-room"
        )
        assert claims["video"]["canPublishSources"] == ["microphone"]
        assert claims["video"]["canPublishData"] is False
        assert loads(claims["metadata"]) == {"role": "buyer"}
        assert (
            "roomAdmin" not in claims["video"] and "roomRecord" not in claims["video"]
        )
        assert b'"max_participants":2' in route.calls.last.request.content
        route.mock(return_value=httpx.Response(503))
        with pytest.raises(ServiceUnavailableError):
            await join(room, user)
    monkeypatch.setattr(settings, "app_env", "production")
    assert not configured()


async def test_disabled_voice_keeps_text_configuration(monkeypatch):
    monkeypatch.setattr(settings, "voice_enabled", False)
    with pytest.raises(ServiceUnavailableError):
        await join(SimpleNamespace(id="room"), SimpleNamespace(id="user"))
