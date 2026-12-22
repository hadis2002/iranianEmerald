from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Protocol

import httpx

from app.config import settings

log = logging.getLogger(__name__)


class SmsDeliveryError(RuntimeError):
    pass


@dataclass
class SmsResult:
    provider: str
    accepted: bool
    message_id: str | None = None
    development_code: str | None = None


class SmsProvider(Protocol):
    name: str
    async def send_otp(self, mobile: str, code: str) -> SmsResult: ...
    async def send_text(self, mobile: str, text: str) -> SmsResult: ...


class DevelopmentSmsProvider:
    name = "development"
    def check_destination(self, mobile: str) -> None:
        allowed = {value.strip() for value in settings.sms_development_allowed_phones.split(",") if value.strip()}
        if allowed and mobile not in allowed:
            raise SmsDeliveryError("This local test identity is not enabled")

    async def send_otp(self, mobile: str, code: str) -> SmsResult:
        if settings.app_env == "production":
            raise SmsDeliveryError("Development SMS provider is forbidden in production")
        self.check_destination(mobile)
        log.info("Development SMS accepted mobile_suffix=%s", mobile[-4:])
        return SmsResult(self.name, True, development_code=code)

    async def send_text(self, mobile: str, text: str) -> SmsResult:
        if settings.app_env == "production":
            raise SmsDeliveryError("Development SMS provider is forbidden in production")
        self.check_destination(mobile)
        log.info("Development notification SMS accepted mobile_suffix=%s", mobile[-4:])
        return SmsResult(self.name, True)


class SmsIrProvider:
    name = "smsir"
    async def send_otp(self, mobile: str, code: str) -> SmsResult:
        payload = {"mobile": mobile, "templateId": settings.smsir_template_id, "parameters": [{"name": settings.smsir_parameter_name, "value": code}]}
        return await self._post("https://api.sms.ir/v1/send/verify", payload)

    async def send_text(self, mobile: str, text: str) -> SmsResult:
        if not settings.smsir_line_number:
            raise SmsDeliveryError("SMSIR_LINE_NUMBER is required for notification SMS")
        return await self._post("https://api.sms.ir/v1/send/bulk", {"lineNumber": settings.smsir_line_number, "messageText": text, "mobiles": [mobile], "sendDateTime": None})

    async def _post(self, url: str, payload: dict) -> SmsResult:
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(url, headers={"X-API-KEY": settings.smsir_api_key, "Content-Type": "application/json"}, json=payload)
            data = response.json()
        except Exception as exc:
            raise SmsDeliveryError("SMS.ir request failed") from exc
        if response.status_code >= 400 or data.get("status") not in {1, "1"}:
            raise SmsDeliveryError("SMS.ir rejected the message")
        message_id = str((data.get("data") or {}).get("messageId") or "") or None
        return SmsResult(self.name, True, message_id=message_id)


class GhasedakProvider:
    name = "ghasedak"
    async def send_otp(self, mobile: str, code: str) -> SmsResult:
        payload = {"receptors": [{"mobile": mobile, "clientReferenceId": f"otp-{mobile[-4:]}"}], "templateName": settings.ghasedak_template_name, "param1": code, "isVoice": False, "udh": False}
        return await self._post("https://gateway.ghasedak.me/rest/api/v1/WebService/SendOtpWithParams", payload)

    async def send_text(self, mobile: str, text: str) -> SmsResult:
        payload = {"lineNumber": settings.ghasedak_line_number or None, "receptor": mobile, "message": text, "clientReferenceId": f"event-{mobile[-4:]}", "udh": False}
        return await self._post("https://gateway.ghasedak.me/rest/api/v1/WebService/SendSingleSMS", payload)

    async def _post(self, url: str, payload: dict) -> SmsResult:
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(url, headers={"ApiKey": settings.ghasedak_api_key, "Content-Type": "application/json"}, json=payload)
            data = response.json()
        except Exception as exc:
            raise SmsDeliveryError("Ghasedak request failed") from exc
        success = data.get("IsSuccess", data.get("isSuccess"))
        if response.status_code >= 400 or success is not True:
            raise SmsDeliveryError("Ghasedak rejected the message")
        message_id = str(data.get("MessageId") or data.get("messageId") or "") or None
        return SmsResult(self.name, True, message_id=message_id)


class SmsService:
    def provider(self) -> SmsProvider:
        if not settings.sms_ready:
            raise SmsDeliveryError("SMS provider is not configured")
        if settings.sms_provider == "development":
            return DevelopmentSmsProvider()
        if settings.sms_provider == "smsir":
            return SmsIrProvider()
        if settings.sms_provider == "ghasedak":
            return GhasedakProvider()
        raise SmsDeliveryError("Unsupported SMS provider")

    async def send_otp(self, mobile: str, code: str) -> SmsResult:
        return await self.provider().send_otp(mobile, code)

    async def send_text(self, mobile: str, text: str) -> SmsResult:
        return await self.provider().send_text(mobile, text)


sms_service = SmsService()
