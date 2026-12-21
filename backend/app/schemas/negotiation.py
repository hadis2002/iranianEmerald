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


class OfferIn(ChangeIn):
    terms: QuoteCreateIn


class DecisionIn(ChangeIn):
    version: int = Field(ge=1)
    action: Literal["approve", "reject"]
