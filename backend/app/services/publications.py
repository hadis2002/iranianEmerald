"""Versioned public product data and terms. Commercial activation is separate."""
import json
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import select

from app.config import settings
from app.exceptions import BadRequestError, ConflictError
from app.models import Publication
from app.services.media import ReviewedMedia
from app.utils.helpers import loads

LOCALES = {"en", "fa", "tr", "ar"}
MARKETS = {"retail", "retail_foreign", "wholesale", "wholesale_foreign", "export"}
SECTIONS = MARKETS | {"privacy", "shipping", "refunds", "crypto", "safety"}
NUTRIENTS = {"energy", "protein", "fat", "saturated", "carbs", "sugar", "fiber", "salt"}
DEFAULT = json.loads(Path(__file__).with_name("terms.json").read_text(encoding="utf-8"))


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Business(Strict):
    entity: Literal["individual", "company"] = "individual"
    activity: Literal["individual", "company", "store", "supermarket", "hypermarket", "restaurant",
                      "cafe", "hotel", "confectionery", "wholesaler", "distributor", "importer",
                      "catering", "organization", "other"] = "individual"
    company: str = Field(default="", max_length=180)
    representative: str = Field(default="", max_length=180)
    description: str = Field(default="", max_length=240)

    @model_validator(mode="after")
    def required_fields(self):
        if self.entity == "company" and not self.company:
            raise ValueError("Business name required")
        if self.activity == "other" and not self.description:
            raise ValueError("Describe this activity")
        return self


class Label(Strict):
    producer: str = Field(default="", max_length=600)
    origin: str = Field(default="", max_length=250)
    ingredients: str = Field(default="", max_length=1500)
    allergens: str = Field(default="", max_length=800)
    storage: str = Field(default="", max_length=1500)
    handling: str = Field(default="", max_length=800)
    permits: str = Field(default="", max_length=1200)
    contact: str = Field(default="", max_length=800)


class DocumentText(Strict):
    heading: str = Field(default="", max_length=120, pattern=r"^[^<>]*$")
    footer: str = Field(default="", max_length=500, pattern=r"^[^<>]*$")


class Templates(Strict):
    proforma: DocumentText = Field(default_factory=DocumentText)
    invoice: DocumentText = Field(default_factory=DocumentText)
    contract: DocumentText = Field(default_factory=DocumentText)
    packing: DocumentText = Field(default_factory=DocumentText)


def blank_templates():
    return {language: Templates() for language in LOCALES}


class Content(Strict):
    media: list[ReviewedMedia] = Field(default_factory=list, max_length=12)
    templates: dict[str, Templates] = Field(default_factory=blank_templates)
    terms: dict[str, dict[str, str]]
    labels: dict[str, Label]
    nutrition: dict[str, Decimal | None] = Field(default_factory=dict)
    minimum_g: dict[str, int | None] = Field(default_factory=dict)
    shelf_days: int | None = Field(default=None, ge=1, le=3650)
    remaining_days: int | None = Field(default=None, ge=1, le=3650)
    preparation_days: int | None = Field(default=None, ge=0, le=365)
    customs_code: str = Field(default="", pattern=r"^([0-9]{6,12})?$")

    @model_validator(mode="after")
    def validate_publication(self):
        if any(set(group) != LOCALES for group in (self.terms, self.labels, self.templates)):
            raise ValueError("All four locales required")
        for value in self.terms.values():
            if set(value) != SECTIONS or any(not 15 <= len(t) <= 4000 for t in value.values()):
                raise ValueError("Complete all terms")
        for key, amount in self.nutrition.items():
            if key not in NUTRIENTS or (amount is not None and not 0 <= amount <= (1000 if key == "energy" else 100)):
                raise ValueError("Invalid nutrition per 100 g")
        for key, grams in self.minimum_g.items():
            if key not in MARKETS or (grams is not None and not 1 <= grams <= 100_000_000):
                raise ValueError("Invalid minimum")
        if self.remaining_days and self.shelf_days and self.remaining_days > self.shelf_days:
            raise ValueError("Remaining shelf life exceeds shelf life")
        return self


class Publish(Strict):
    previous: int = Field(ge=0)
    reviewed: Literal[True]
    content: Content


def default_content():
    return Content(terms=DEFAULT, labels={k: Label() for k in LOCALES}).model_dump(mode="json")


async def publication(db, version=None):
    if version is None:
        row = await db.scalar(select(Publication).order_by(Publication.version.desc()).limit(1))
    else:
        row = await db.get(Publication, version)
    if row:
        content = loads(row.data_json, {})
        content.setdefault("media", [])
        if "templates" not in content:
            content["templates"] = {key: value.model_dump() for key, value in blank_templates().items()}
        return {"version": row.version, "content": content, "published_at": row.created_at}
    if version:
        raise BadRequestError("Unknown version")
    return {"version": 0, "content": default_content(), "published_at": None}


async def check_market(db, sale, grams, consent=None):
    entry = await publication(db)
    content = entry["content"]
    if settings.app_env == "production" and (
        not entry["version"] or not content["minimum_g"].get(sale.packaging_channel)
        or not content.get("remaining_days") or not content.get("shelf_days")
        or any(not all(label.values()) for label in content["labels"].values())
    ):
        raise BadRequestError("Product approval required")
    minimum = content["minimum_g"].get(sale.packaging_channel)
    if minimum and grams < minimum:
        raise BadRequestError("Below approved minimum", details={"minimum_g": minimum})
    if consent is None:
        return entry["version"]
    if consent != entry["version"]:
        raise ConflictError("Terms changed. Read the current terms before accepting.")
    return {"version": consent, "accepted_at": datetime.now(UTC).isoformat(),
            "market": sale.packaging_channel, "remaining_days": content["remaining_days"],
            "shelf_days": content["shelf_days"]}
