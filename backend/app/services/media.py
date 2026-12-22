"""Reviewed, locally served media and public provenance, without remote fetches."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

IMAGE_PATH = r"^/media/(?:product|packaging)/[A-Za-z0-9][A-Za-z0-9_.-]*\.(?:webp|png|jpg|jpeg)$"
PACKAGING_IMAGE_PATH = IMAGE_PATH.replace("(?:product|packaging)", "packaging")


class ReviewedMedia(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    kind: Literal["image", "video"]
    path: str = Field(min_length=1, max_length=250)
    poster: str = Field(default="", max_length=250)
    alt: dict[str, str]
    classification: Literal["brand", "illustrative"]
    source: str = Field(min_length=4, max_length=500)
    credited_to: str = Field(min_length=1, max_length=180)
    license: str = Field(min_length=4, max_length=500)
    rights_confirmed: Literal[True]

    @model_validator(mode="after")
    def validate_reviewed_media(self):
        import re
        pattern = IMAGE_PATH if self.kind == "image" else r"^/media/product/[A-Za-z0-9][A-Za-z0-9_.-]*\.(?:mp4|webm)$"
        if not re.fullmatch(pattern, self.path) or (self.kind == "video" and not re.fullmatch(IMAGE_PATH, self.poster)):
            raise ValueError("Use approved local media paths and a valid video poster")
        if set(self.alt) != {"fa", "en", "ar", "tr"} or any(not 1 <= len(value.strip()) <= 240 for value in self.alt.values()):
            raise ValueError("Complete all four alternative descriptions")
        return self
