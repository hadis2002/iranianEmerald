from __future__ import annotations

import logging

import httpx

from app.config import settings

log = logging.getLogger(__name__)


async def send_telegram(text: str) -> bool:
    if not settings.telegram_enabled or not settings.telegram_bot_token or not settings.telegram_admin_chat_id:
        return False
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            response = await client.post(
                f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage",
                json={"chat_id": settings.telegram_admin_chat_id, "text": text[:3500]},
            )
        if response.status_code >= 400:
            log.warning("Telegram delivery failed: %s %s", response.status_code, response.text[:200])
            return False
        return True
    except Exception:
        log.exception("Telegram delivery error")
        return False
