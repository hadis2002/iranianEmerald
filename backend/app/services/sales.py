"""Policy shared by checkout, request review, conversion and settlement."""
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal

from app.config import settings
from app.exceptions import BadRequestError
from app.services.locations import COUNTRIES
from app.services.receiving import receiving

DESTINATIONS = frozenset(row["code"] for row in COUNTRIES)


@dataclass(frozen=True)
class Sale:
    channel: str
    country: str

    def __post_init__(self):
        if self.channel not in {"retail", "wholesale", "export"} or self.country not in DESTINATIONS:
            raise BadRequestError("Invalid sales channel or destination")
        if self.channel == "export" and not self.foreign:
            raise BadRequestError("Export requires an international destination")

    @property
    def foreign(self):
        return self.country != "IR"

    @property
    def currency(self):
        return "USD" if self.foreign else "IRR"

    @property
    def packaging_channel(self):
        return self.channel + ("_foreign" if self.foreign and self.channel != "export" else "")

    @property
    def contract(self):
        return self.foreign and self.channel != "retail"

    @property
    def review(self):
        return self.foreign or self.channel != "retail"

    async def check_open(self, db):
        config = await receiving(db)
        if settings.app_env == "production" and not (
            settings.sales_approved and config.seller and config.safety
        ):
            raise BadRequestError("Commercial activation pending")
        if not self.foreign and not config.bank():
            raise BadRequestError("Bank details not configured")
        if self.foreign and settings.app_env == "production":
            config.wallet()


async def snapshot(db, sale: Sale) -> dict:
    config = await receiving(db)
    return {"seller": config.seller, "safety": config.safety, "receiving_version": config.version,
            "bank": {} if sale.foreign else config.bank(), "contract_required": sale.contract}


def utc(value: datetime) -> datetime:
    return value.astimezone(timezone.utc) if value.tzinfo else value.replace(tzinfo=timezone.utc)


def check_total(amount: Decimal, currency: str):
    if amount <= 0 or amount >= Decimal("1000000000000") or (
        currency == "IRR" and amount != amount.to_integral_value()
    ):
        raise BadRequestError("Invalid total for settlement currency")
