"""Public receiving instructions only. Environment approval remains independent."""
import re
from typing import Literal

from pydantic import Field, model_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.config import settings
from app.exceptions import BadRequestError, ConflictError
from app.models import AuditLog, SiteSetting
from app.services.publications import Strict
from app.utils.helpers import dumps, loads

KEY = "sales-receiving-v1"


class Receiving(Strict):
    version: int = Field(ge=0)
    seller: str = Field(max_length=1000)
    safety: str = Field(max_length=2000)
    bank_enabled: bool
    name: str = Field(max_length=100)
    holder: str = Field(max_length=160)
    card_number: str = Field(max_length=24)
    sheba: str = Field(max_length=28)
    crypto_enabled: bool
    asset: str = Field(max_length=20)
    network: str = Field(max_length=64)
    address: str = Field(max_length=150)
    confirmations: int = Field(ge=0, le=100000)
    instructions: str = Field(default="", max_length=1000)

    def bank(self):
        card = re.sub(r"[ -]", "", self.card_number)
        if not self.bank_enabled or not self.name or not self.holder or not re.fullmatch(r"[0-9]{16}", card):
            return {}
        if settings.app_env == "production" and (not settings.sales_approved or card == "6037997400000000"):
            return {}
        return {"name": self.name, "holder": self.holder, "card_number": self.card_number,
                "sheba": "" if self.sheba == "IR" + "0" * 24 else self.sheba}

    def wallet(self):
        if not (self.crypto_enabled and self.asset and self.network and self.confirmations
                and re.fullmatch(r"[A-Za-z0-9:_-]{16,150}", self.address)):
            raise BadRequestError("Verified public receiving address required")
        return self.model_dump(include={"asset", "network", "address", "confirmations", "instructions"})


class ChangeReceiving(Strict):
    reviewed: Literal[True]
    data: Receiving

    @model_validator(mode="after")
    def check_instructions(self):
        item = self.data
        if not item.seller or not item.safety:
            raise ValueError("Seller and safety data required")
        if item.bank_enabled and not item.bank():
            raise ValueError("Invalid bank details")
        if item.sheba and not re.fullmatch(r"IR[0-9]{24}", item.sheba):
            raise ValueError("Invalid IBAN format")
        if item.crypto_enabled:
            item.wallet()
        if item.address and not re.fullmatch(r"[A-Za-z0-9:_-]{16,150}", item.address):
            raise ValueError("Only a public address is accepted")
        return self


async def receiving(db) -> Receiving:
    if KEY not in db.info:
        row = await db.get(SiteSetting, KEY)
        if row:
            db.info[KEY] = Receiving.model_validate_json(row.value_json)
        else:
            db.info[KEY] = Receiving(
                version=0, seller=settings.seller_identity, safety=settings.food_safety_info,
                bank_enabled=True, name=settings.bank_name, holder=settings.bank_holder,
                card_number=settings.bank_card_number, sheba=settings.bank_sheba,
                crypto_enabled=settings.crypto_enabled, asset=settings.crypto_asset,
                network=settings.crypto_network, address=settings.crypto_address,
                confirmations=settings.crypto_confirmations,
            )
    return db.info[KEY]


async def save_receiving(db, data, actor_id):
    row = await db.scalar(select(SiteSetting).where(SiteSetting.key == KEY).with_for_update())
    version = loads(row.value_json, {})["version"] if row else 0
    if data.version != version:
        raise ConflictError("Instructions changed. Reload before saving.")
    if not row:
        row = SiteSetting(key=KEY)
        db.add(row)
    data.version += 1
    row.value_json = data.model_dump_json()
    db.add(AuditLog(actor_id=actor_id, action="receiving.update", entity_type="settings", entity_id=KEY,
                    after_json=dumps({"version": data.version, "bank_enabled": data.bank_enabled,
                                      "crypto_enabled": data.crypto_enabled})))
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError("Instructions changed") from exc
    db.info[KEY] = data
    return data
