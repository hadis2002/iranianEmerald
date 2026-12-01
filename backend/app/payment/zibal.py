from __future__ import annotations

import json
from decimal import Decimal
from typing import Any

import httpx

from app.config import settings
from app.exceptions import PaymentError, ServiceUnavailableError


class ZibalClient:
    def __init__(self) -> None:
        self.merchant = settings.zibal_merchant
        self.base = settings.zibal_base_url.rstrip("/")

    async def request_payment(self, amount: Decimal, callback_url: str, order_id: str, description: str) -> dict[str, Any]:
        if settings.zibal_mock:
            track_id = abs(hash(order_id)) % 10_000_000
            return {"result": 100, "trackId": track_id, "message": "mock", "payUrl": f"{settings.frontend_url}/checkout/pay-mock?trackId={track_id}"}
        payload = {
            "merchant": self.merchant,
            "amount": int(amount),
            "callbackUrl": callback_url,
            "description": description,
            "orderId": order_id,
        }
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(f"{self.base}/v1/request", json=payload)
        except httpx.HTTPError as exc:
            raise ServiceUnavailableError("Payment gateway is offline") from exc
        data = response.json()
        if data.get("result") != 100:
            raise PaymentError(data.get("message") or "Payment request failed", code="zibal_request_failed")
        track_id = data["trackId"]
        data["payUrl"] = f"{self.base}/start/{track_id}"
        data["raw"] = json.dumps(data)
        return data

    async def verify(self, track_id: int | str) -> dict[str, Any]:
        if settings.zibal_mock:
            return {
                "result": 100,
                "refNumber": f"MOCK-{track_id}",
                "amount": None,
                "status": 1,
                "message": "mock verified",
            }
        payload = {"merchant": self.merchant, "trackId": int(track_id)}
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(f"{self.base}/v1/verify", json=payload)
        except httpx.HTTPError as exc:
            raise ServiceUnavailableError("Payment gateway is offline") from exc
        data = response.json()
        return data


zibal_client = ZibalClient()
