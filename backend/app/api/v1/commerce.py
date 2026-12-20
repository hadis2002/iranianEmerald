from fastapi import APIRouter, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.deps import AdminUser, CurrentUser, DbSession
from app.exceptions import ConflictError, NotFoundError
from app.models import Address, AuditLog, BusinessProfile, Order, Publication, User
from app.services.publications import Business, Publish, publication
from app.utils.helpers import loads

router = APIRouter(tags=["commerce"])


async def profile(db, user_id):
    row = await db.get(BusinessProfile, user_id)
    return loads(row.data_json, {}) if row else Business().model_dump()


@router.get("/account/business")
async def business(db: DbSession, user: CurrentUser):
    return await profile(db, user.id)


@router.put("/account/business")
async def update_business(payload: Business, db: DbSession, user: CurrentUser):
    await db.scalar(select(User.id).where(User.id == user.id).with_for_update())
    row = await db.get(BusinessProfile, user.id)
    if not row:
        row = BusinessProfile(user_id=user.id)
        db.add(row)
    row.data_json = payload.model_dump_json()
    await db.commit()
    return payload


@router.get("/admin/customers/{user_id}/history")
async def customer_history(user_id: str, db: DbSession, admin: AdminUser, offset: int = Query(0, ge=0)):
    user = await db.get(User, user_id)
    if not user or user.role != "customer":
        raise NotFoundError("Customer not found")
    orders = (await db.execute(select(Order.order_number, Order.status, Order.total, Order.currency, Order.created_at)
        .where(Order.user_id == user_id).order_by(Order.created_at.desc(), Order.id).offset(offset).limit(21))).mappings()
    places = (await db.execute(select(Address.label, Address.full_name, Address.country, Address.city,
        Address.line1, Address.postal_code).where(Address.user_id == user_id))).mappings()
    return {"business": await profile(db, user_id), "addresses": list(places), "orders": list(orders)}


@router.get("/sales/terms")
async def public_information(db: DbSession, version: int | None = Query(None, ge=0)):
    return await publication(db, version)


@router.post("/admin/publications")
async def publish(payload: Publish, db: DbSession, admin: AdminUser):
    current = await publication(db)
    if payload.previous != current["version"]:
        raise ConflictError("Refresh before publishing")
    version = payload.previous + 1
    db.add(Publication(version=version, author_id=admin.id, data_json=payload.content.model_dump_json()))
    db.add(AuditLog(actor_id=admin.id, entity_type="publication", entity_id=str(version), action="terms.publish"))
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise ConflictError("Concurrent publication") from exc
    return await publication(db, version)
