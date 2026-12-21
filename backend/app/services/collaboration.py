"""All generated output is a reviewable draft. This module cannot accept commercial offers."""
import re
import unicodedata
from collections import Counter
from datetime import UTC, datetime
from typing import Literal

from pydantic import Field
from sqlalchemy import func, select

from app.exceptions import BadRequestError, ConflictError, ForbiddenError
from app.models import AuditLog, CollaborationArtifact, CollaborationConsent, User
from app.schemas.negotiation import ChangeIn
from app.services.negotiation import change, role
from app.services.publications import Strict
from app.utils.helpers import dumps, loads


class ConsentIn(ChangeIn):
    processing: bool
    recording: bool


class JobIn(ChangeIn):
    kind: Literal["summary", "translation", "extraction", "draft"]
    source_text: str = Field(min_length=4, max_length=24000)
    language: Literal["auto", "fa", "en", "ar", "tr"] = "auto"


class EditIn(ChangeIn):
    source_id: str
    content: str = Field(min_length=1, max_length=32000)
    language: str = Field(pattern=r"^[a-z]{2,3}$|^auto$")


class ExtractedTerm(Strict):
    # This schema is never used for agreements; no "agreed" value is accepted.
    name: str = Field(min_length=1, max_length=120)
    value: str = Field(min_length=1, max_length=1000)
    state: Literal["proposed", "needs_review", "rejected"] = "needs_review"


class Generated(Strict):
    content: str = Field(min_length=1, max_length=32000)
    language: str = Field(pattern=r"^[a-z]{2,3}$")
    uncertain: bool = True
    terms: list[ExtractedTerm] = Field(default_factory=list, max_length=50)


def numeric_tokens(text):
    normal = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in unicodedata.normalize("NFKC", text))
    return Counter(re.findall(r"\d+(?:[.,٫٬]\d+)*", normal))


def validate_numbers(source, result, *, exact=False):
    before, after = numeric_tokens(source), numeric_tokens(result)
    if (exact and before != after) or any(count > before[value] for value, count in after.items()):
        raise ValueError("numeric_mismatch")
    # Currency codes must survive verbatim; source amounts are never recalculated.
    if exact:
        currencies = Counter(re.findall(r"\b(?:USD|IRR|EUR|TRY|AED|USDT|USDC)\b", source))
        if currencies != Counter(re.findall(r"\b(?:USD|IRR|EUR|TRY|AED|USDT|USDC)\b", result)):
            raise ValueError("currency_mismatch")
        protected=r"\b(?:kg|g|cm|mm|m3|EXW|FCA|CPT|CIP|DAP|DPU|DDP|FAS|FOB|CFR|CIF)\b"
        if Counter(re.findall(protected,source))!=Counter(re.findall(protected,result)):
            raise ValueError("unit_or_delivery_rule_mismatch")


async def consents(db, room_id):
    rows = (await db.scalars(select(CollaborationConsent).where(CollaborationConsent.room_id == room_id))).all()
    return {row.side: {**loads(row.data_json), "version":row.version, "by":row.author_id} for row in rows}


async def require_consent(db, room_id, *, recording=False):
    current = await consents(db, room_id)
    if any(not current.get(side, {}).get("processing") or (recording and not current.get(side, {}).get("recording"))
           for side in ("buyer", "seller")):
        raise ForbiddenError("Both parties must consent")
    return current


async def set_consent(db, room, user, payload):
    await change(db, room, payload.revision, user, "consent")
    row = await db.get(CollaborationConsent, (room.id, role(user)))
    if not row:
        row = CollaborationConsent(room_id=room.id, side=role(user), author_id=user.id, version=0)
        db.add(row)
    row.author_id = user.id
    row.version += 1
    row.data_json = dumps({"processing":payload.processing, "recording":payload.recording, "policy":"collaboration-2026-12-21"})
    row.updated_at = datetime.now(UTC)
    db.add(AuditLog(actor_id=user.id,action="collaboration.consent",entity_type="negotiation",entity_id=room.id,
        after_json=dumps({"side":row.side,"version":row.version,"processing":payload.processing,
                          "recording":payload.recording,"policy":"collaboration-2026-12-21"})))
    await db.flush()


async def artifact(db, room, user_id, kind, content, language, provenance, source_id=None):
    version = await db.scalar(select(func.max(CollaborationArtifact.version)).where(
        CollaborationArtifact.room_id == room.id, CollaborationArtifact.kind == kind))
    user=await db.execute(select(User.first_name,User.last_name).where(User.id==user_id))
    name=" ".join(filter(None,user.first() or []))[:180]
    row = CollaborationArtifact(room_id=room.id, author_id=user_id, author_name=name, kind=kind,
        content=content, language=language, provenance=provenance, version=(version or 0)+1, source_id=source_id)
    db.add(row)
    await db.flush()
    return row


async def edit(db, room, user, payload):
    source = await db.get(CollaborationArtifact, payload.source_id)
    if not source or source.room_id != room.id or source.kind == "source":
        raise BadRequestError("Artifact unavailable")
    await change(db, room, payload.revision, user, "artifact_edit")
    newer = await db.scalar(select(CollaborationArtifact.id).where(
        CollaborationArtifact.room_id == room.id, CollaborationArtifact.source_id == source.id,
        CollaborationArtifact.kind == source.kind, CollaborationArtifact.provenance == "human").limit(1))
    if newer:
        raise ConflictError("Edit the latest version")
    return await artifact(db, room, user.id, source.kind, payload.content, payload.language, "human", source.id)


def artifact_out(row):
    return {key:getattr(row,key) for key in ("id","kind","version","author_id","author_name","source_id","content","language","provenance","created_at")}
