import httpx
import pytest
import respx

from app.config import Settings, settings
from app.notifications.sms import (
    DevelopmentSmsProvider,
    GhasedakProvider,
    SmsDeliveryError,
    SmsIrProvider,
)

pytestmark = pytest.mark.asyncio


def _config(**overrides):
    values = {"app_env": "development", "sms_enabled": True, "sms_provider": "development"}
    values.update(overrides)
    return Settings(**values)


async def test_development_provider_returns_code_only_outside_production(monkeypatch):
    monkeypatch.setattr(settings, "app_env", "development")
    result = await DevelopmentSmsProvider().send_otp("09123456789", "123456")
    assert result.accepted is True
    assert result.development_code == "123456"
    monkeypatch.setattr(settings, "app_env", "production")
    with pytest.raises(SmsDeliveryError):
        await DevelopmentSmsProvider().send_otp("09123456789", "123456")


async def test_sms_provider_configuration_guards_production():
    assert _config().sms_ready is True
    prod = _config(app_env="production", frontend_url="https://shop.example.com")
    assert prod.sms_ready is False
    assert prod.sms_config_errors()
    assert _config(sms_provider="smsir", smsir_api_key="key", smsir_template_id=42).sms_ready is True
    assert _config(sms_provider="ghasedak", ghasedak_api_key="key", ghasedak_template_name="otp").sms_ready is True


async def test_mobile_otp_new_user_complete_and_existing_login(client, monkeypatch):
    monkeypatch.setattr(settings, "app_env", "test")
    monkeypatch.setattr(settings, "sms_enabled", True)
    monkeypatch.setattr(settings, "sms_provider", "development")
    requested = await client.post("/api/v1/auth/otp/request", json={"channel": "phone", "destination": "+989123456781", "purpose": "sign_in"})
    assert requested.status_code == 200, requested.text
    request_data = requested.json()
    assert request_data["expires_in"] == 120
    assert request_data["delivery"] == "development"
    assert len(request_data["development_code"]) == 6

    verified = await client.post("/api/v1/auth/otp/verify", json={"challenge_id": request_data["challenge_id"], "code": request_data["development_code"]})
    assert verified.status_code == 200, verified.text
    assert verified.json()["status"] == "new_identity"
    completed = await client.post("/api/v1/auth/otp/complete-profile", json={"registration_token": verified.json()["registration_token"], "first_name": "Mobile", "last_name": "User", "locale": "fa"})
    assert completed.status_code == 200, completed.text
    assert completed.json()["user"]["phone"] == "09123456781"
    assert completed.json()["user"]["is_phone_verified"] is True


async def test_invalid_iranian_mobile_is_rejected(client, monkeypatch):
    monkeypatch.setattr(settings, "app_env", "test")
    monkeypatch.setattr(settings, "sms_provider", "development")
    response = await client.post("/api/v1/auth/otp/request", json={"channel": "phone", "destination": "12345", "purpose": "sign_in"})
    assert response.status_code == 400
    assert response.json()["code"] == "invalid_phone"


async def test_local_phone_preview_is_limited_and_forbidden_in_production(monkeypatch):
    monkeypatch.setattr(settings, "app_env", "test")
    monkeypatch.setattr(settings, "sms_development_allowed_phones", "09120000001,09120000002")
    provider = DevelopmentSmsProvider()
    assert (await provider.send_otp("09120000001", "123456")).development_code == "123456"
    with pytest.raises(SmsDeliveryError):
        await provider.send_otp("09129999999", "123456")
    monkeypatch.setattr(settings, "app_env", "production")
    with pytest.raises(SmsDeliveryError):
        await provider.send_otp("09120000001", "123456")


@respx.mock
async def test_smsir_adapter_sends_verify_template(monkeypatch):
    monkeypatch.setattr(settings, "smsir_api_key", "secret")
    monkeypatch.setattr(settings, "smsir_template_id", 77)
    route = respx.post("https://api.sms.ir/v1/send/verify").mock(return_value=httpx.Response(200, json={"status": 1, "data": {"messageId": 123}}))
    result = await SmsIrProvider().send_otp("09123456789", "456789")
    assert result.accepted and result.message_id == "123"
    sent = route.calls.last.request
    assert sent.headers["X-API-KEY"] == "secret"
    assert b'"templateId":77' in sent.content


@respx.mock
async def test_ghasedak_adapter_sends_otp_template(monkeypatch):
    monkeypatch.setattr(settings, "ghasedak_api_key", "secret")
    monkeypatch.setattr(settings, "ghasedak_template_name", "login-code")
    route = respx.post("https://gateway.ghasedak.me/rest/api/v1/WebService/SendOtpWithParams").mock(return_value=httpx.Response(200, json={"IsSuccess": True, "MessageId": "abc"}))
    result = await GhasedakProvider().send_otp("09123456789", "456789")
    assert result.accepted and result.message_id == "abc"
    sent = route.calls.last.request
    assert sent.headers["ApiKey"] == "secret"
    assert b'"templateName":"login-code"' in sent.content
