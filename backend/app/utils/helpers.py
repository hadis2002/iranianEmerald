import hashlib
import json
import secrets
import re
from datetime import datetime, timezone

UTC = timezone.utc
from decimal import ROUND_HALF_UP, Decimal
from typing import Any


def dumps(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, default=str)


def loads(raw: str | None, default: Any = None) -> Any:
    if not raw:
        return default
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return default


def localized(payload: dict[str, str] | str | None, locale: str = "fa", fallback: str = "") -> str:
    if payload is None:
        return fallback
    if isinstance(payload, str):
        parsed = loads(payload, {})
        if isinstance(parsed, dict):
            payload = parsed
        else:
            return payload
    for key in (locale, "fa", "ar", "tr", "en"):
        value = payload.get(key)
        if value:
            return value
    return next((item for item in payload.values() if item), fallback)


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalize_email(value: str | None) -> str:
    return (value or "").strip().lower()


def normalize_iran_phone(value: str | None) -> str:
    raw = re.sub(r"[^0-9+]", "", value or "")
    if raw.startswith("+98"):
        raw = "0" + raw[3:]
    elif raw.startswith("0098"):
        raw = "0" + raw[4:]
    elif raw.startswith("98") and len(raw) == 12:
        raw = "0" + raw[2:]
    elif raw.startswith("9") and len(raw) == 10:
        raw = "0" + raw
    if not re.fullmatch(r"09\d{9}", raw):
        raise ValueError("invalid_iran_phone")
    return raw


def random_token(nbytes: int = 32) -> str:
    return secrets.token_urlsafe(nbytes)


def generate_number(prefix: str) -> str:
    stamp = datetime.now(UTC).strftime("%y%m%d")
    return f"{prefix}-{stamp}-{secrets.randbelow(900000) + 100000}"


def money(value: Decimal | int | float | str) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def price_for_weight(price_per_kg: Decimal, weight_g: int, quantity: int, extra: Decimal = Decimal("0")) -> Decimal:
    if weight_g <= 0 or quantity <= 0:
        raise ValueError("invalid_quantity")
    line = (price_per_kg * Decimal(weight_g) / Decimal(1000)) * Decimal(quantity)
    return money(line + extra * Decimal(quantity))
