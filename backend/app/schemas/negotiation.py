from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import QuoteCreateIn


class ChangeIn(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    revision: int = Field(ge=0)


class PublishIn(ChangeIn):
    reviewed: Literal[True]


class MessageIn(ChangeIn):
    client_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{8,64}$")
    body: str = Field(min_length=1, max_length=6000)
    language: Literal["auto", "fa", "en", "tr", "ar"] = "auto"
    meeting_at: datetime | None = None


class ProposalLine(BaseModel):
    model_config = ConfigDict(extra='forbid')
    weight_g: int = Field(gt=0,le=100_000_000)
    quantity: int = Field(gt=0,le=1_000_000)
    packaging_code: str = Field(min_length=1,max_length=80)


class OfferIn(ChangeIn):
    terms: QuoteCreateIn
    line: ProposalLine | None = None


class DecisionIn(ChangeIn):
    version: int = Field(ge=1)
    action: Literal["approve", "reject"]
