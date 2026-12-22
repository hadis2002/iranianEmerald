"""Dated research proposals and explicit review, isolated from active pricing."""

from datetime import UTC, date, datetime
from decimal import Decimal
from json import loads as json_loads
from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, Query
from pydantic import Field, HttpUrl, model_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.v1.negotiation import same_origin
from app.deps import AdminUser, DbSession
from app.exceptions import ConflictError, NotFoundError
from app.models import AuditLog, SiteSetting
from app.services.publications import Strict
from app.utils.helpers import dumps, loads

router = APIRouter(
    prefix="/admin/research", tags=["research"], dependencies=[Depends(same_origin)]
)
BUILTIN = {
    row["id"]: row
    for row in json_loads(
        (Path(__file__).parents[2] / "data/pricing-research.json").read_text(
            encoding="utf-8"
        )
    )
}


class ProposalIn(Strict):
    title: str = Field(min_length=4, max_length=180)
    subject: Literal["product", "packaging", "comparison", "shipping", "fx"]
    amount: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    currency: Literal["IRR", "USD", "EUR", "TRY", "AED"]
    unit: Literal["per_kg", "per_item", "per_shipment", "per_unit"]
    minimum_quantity: int | None = Field(default=None, gt=0, le=1_000_000)
    observed_on: date
    source_url: HttpUrl
    notes: str = Field(min_length=10, max_length=2000)

    @model_validator(mode="after")
    def factual_date_and_public_reference(self):
        if (
            self.observed_on > datetime.now(UTC).date()
            or self.source_url.username
            or self.source_url.password
        ):
            raise ValueError("Use an observed date and a source without credentials")
        return self


class ReviewIn(Strict):
    revision: int = Field(ge=0)
    action: Literal["approve", "reject"]
    reviewed: Literal[True]
    note: str = Field(min_length=4, max_length=2000)


def base(row):
    return {**row, "status": "proposed", "revision": 0, "review": None}


@router.get("")
async def list_research(
    db: DbSession, admin: AdminUser, page: int = Query(default=1, ge=1)
):
    keys = ["research:" + key for key in BUILTIN]
    rows = (
        await db.scalars(
            select(SiteSetting)
            .where(
                SiteSetting.key.startswith("research:"), SiteSetting.key.not_in(keys)
            )
            .order_by(SiteSetting.updated_at.desc(), SiteSetting.key)
            .offset((page - 1) * 50)
            .limit(51)
        )
    ).all()
    items = [loads(row.value_json) for row in rows[:50]]
    if page == 1:
        saved = {
            row.key: loads(row.value_json)
            for row in (
                await db.scalars(select(SiteSetting).where(SiteSetting.key.in_(keys)))
            ).all()
        }
        items = [
            saved.get("research:" + key, base(row)) for key, row in BUILTIN.items()
        ] + items
    return {"items": items, "more": len(rows) > 50}


@router.post("")
async def propose(payload: ProposalIn, db: DbSession, admin: AdminUser):
    row = base(
        {
            **payload.model_dump(mode="json"),
            "id": uuid4().hex,
            "created_by": admin.id,
            "created_at": datetime.now(UTC).isoformat(),
        }
    )
    db.add(SiteSetting(key="research:" + row["id"], value_json=dumps(row)))
    db.add(
        AuditLog(
            actor_id=admin.id,
            action="research.propose",
            entity_type="research",
            entity_id=row["id"],
            after_json=dumps(row),
        )
    )
    await db.commit()
    return row


@router.post("/{proposal_id}/review")
async def review(proposal_id: str, payload: ReviewIn, db: DbSession, admin: AdminUser):
    stored = await db.scalar(
        select(SiteSetting)
        .where(SiteSetting.key == "research:" + proposal_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    row = (
        loads(stored.value_json)
        if stored
        else base(BUILTIN[proposal_id])
        if proposal_id in BUILTIN
        else None
    )
    if not row:
        raise NotFoundError()
    if row["revision"] != payload.revision or row["status"] != "proposed":
        raise ConflictError(
            "Research was already reviewed; original observations cannot be overwritten"
        )
    before = dumps(row)
    row.update(
        status="approved" if payload.action == "approve" else "rejected",
        revision=row["revision"] + 1,
        review={
            "by": admin.id,
            "at": datetime.now(UTC).isoformat(),
            "note": payload.note,
        },
    )
    if stored:
        stored.value_json = dumps(row)
    else:
        db.add(SiteSetting(key="research:" + proposal_id, value_json=dumps(row)))
    db.add(
        AuditLog(
            actor_id=admin.id,
            action="research.review",
            entity_type="research",
            entity_id=proposal_id,
            before_json=before,
            after_json=dumps(row),
        )
    )
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError("Concurrent research review") from exc
    return row
