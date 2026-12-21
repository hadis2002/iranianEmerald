from datetime import UTC, datetime

from fastapi import APIRouter, Request
from sqlalchemy import func, select

from app.deps import CurrentUser, DbSession
from app.exceptions import BadRequestError, NotFoundError
from app.models import Address, Order, UserPreference
from app.notifications.language import (
    country_for_request,
    get_preference,
    language_for_country,
)
from app.schemas.common import AddressIn, EmailLanguagePreferenceIn, PreferencesIn

router = APIRouter(prefix="/account", tags=["account"])


def address_out(row: Address) -> dict:
    return {
        "id": row.id,
        "label": row.label,
        "full_name": row.full_name,
        "phone": row.phone,
        "country": row.country,
        "province": row.province,
        "city": row.city,
        "postal_code": row.postal_code,
        "line1": row.line1,
        "line2": row.line2,
        "delivery_instructions": row.delivery_instructions,
        "is_default": row.is_default,
        "created_at": row.created_at,
        "updated_at": row.updated_at,
    }


async def set_only_default(db: DbSession, user_id: str, selected_id: str) -> None:
    rows = (await db.scalars(select(Address).where(Address.user_id == user_id))).all()
    for row in rows:
        row.is_default = row.id == selected_id


@router.get("/overview")
async def overview(user: CurrentUser, db: DbSession):
    active_states = {"pending_confirmation", "awaiting_payment", "awaiting_contract", "confirmed",
                     "paid", "processing", "preparing", "ready_to_ship", "shipped"}
    count, active = (await db.execute(select(func.count(Order.id),
        func.count(Order.id).filter(Order.status.in_(active_states))).where(Order.user_id == user.id))).one()
    latest = await db.scalar(select(Order).where(Order.user_id == user.id)
                             .order_by(Order.created_at.desc(), Order.id).limit(1))
    address_count = await db.scalar(select(func.count(Address.id)).where(Address.user_id == user.id))
    methods = sum(bool(value) for value in (user.email and user.is_email_verified, user.phone and user.is_phone_verified, user.google_sub))
    profile_fields = [user.first_name, user.last_name]
    completion = round(sum(bool(item) for item in profile_fields) / len(profile_fields) * 100)
    return {
        "profile_completion": completion,
        "order_count": count,
        "active_order_count": active,
        "address_count": int(address_count or 0),
        "sign_in_method_count": methods,
        "recommend_alternative_sign_in": methods < 2,
        "latest_order": None if not latest else {
            "id": latest.id,
            "order_number": latest.order_number,
            "status": latest.status,
            "total": str(latest.total),
            "currency": latest.currency,
            "created_at": latest.created_at,
        },
    }


@router.get("/addresses")
async def addresses(user: CurrentUser, db: DbSession):
    rows = (await db.scalars(select(Address).where(Address.user_id == user.id).order_by(Address.is_default.desc(), Address.created_at.desc()))).all()
    return [address_out(row) for row in rows]


@router.post("/addresses")
async def create_address(payload: AddressIn, user: CurrentUser, db: DbSession):
    row = Address(user_id=user.id, **payload.model_dump())
    db.add(row)
    await db.flush()
    existing_count = await db.scalar(select(func.count(Address.id)).where(Address.user_id == user.id))
    if payload.is_default or existing_count == 1:
        await set_only_default(db, user.id, row.id)
    await db.commit()
    await db.refresh(row)
    return address_out(row)


@router.patch("/addresses/{address_id}")
async def update_address(address_id: str, payload: AddressIn, user: CurrentUser, db: DbSession):
    row = await db.scalar(select(Address).where(Address.id == address_id, Address.user_id == user.id))
    if not row:
        raise NotFoundError("Address not found")
    for field, value in payload.model_dump().items():
        setattr(row, field, value)
    row.updated_at = datetime.now(UTC)
    if payload.is_default:
        await set_only_default(db, user.id, row.id)
    await db.commit()
    await db.refresh(row)
    return address_out(row)


@router.delete("/addresses/{address_id}")
async def delete_address(address_id: str, user: CurrentUser, db: DbSession):
    row = await db.scalar(select(Address).where(Address.id == address_id, Address.user_id == user.id))
    if not row:
        raise NotFoundError("Address not found")
    was_default = row.is_default
    await db.delete(row)
    await db.flush()
    if was_default:
        replacement = await db.scalar(select(Address).where(Address.user_id == user.id).order_by(Address.created_at.desc()))
        if replacement:
            replacement.is_default = True
    await db.commit()
    return {"code": "ok"}


@router.post("/addresses/{address_id}/default")
async def default_address(address_id: str, user: CurrentUser, db: DbSession):
    row = await db.scalar(select(Address).where(Address.id == address_id, Address.user_id == user.id))
    if not row:
        raise NotFoundError("Address not found")
    await set_only_default(db, user.id, row.id)
    await db.commit()
    return address_out(row)


@router.get("/preferences")
async def preferences(user: CurrentUser, db: DbSession):
    row = await db.scalar(select(UserPreference).where(UserPreference.user_id == user.id))
    if not row:
        row = UserPreference(user_id=user.id, interface_locale=user.locale, message_locale=user.locale)
        db.add(row)
        await db.commit()
        await db.refresh(row)
    return {field: getattr(row, field) for field in PreferencesIn.model_fields}


@router.put("/preferences")
async def update_preferences(payload: PreferencesIn, user: CurrentUser, db: DbSession):
    row = await db.scalar(select(UserPreference).where(UserPreference.user_id == user.id))
    if not row:
        row = UserPreference(user_id=user.id)
        db.add(row)
    for field, value in payload.model_dump().items():
        setattr(row, field, value)
    user.locale = payload.interface_locale
    await db.commit()
    return payload


@router.get("/email-preferences")
async def email_preferences(user: CurrentUser, db: DbSession):
    eligible = bool(user.email and (user.is_email_verified or user.google_sub))
    if not eligible:
        return {"eligible": False}
    row = await get_preference(db, user.id, create=True)
    await db.commit()
    return {
        "eligible": True,
        "email_language": row.email_language if row.email_language_source == "manual" and row.email_language in {"fa", "en"} else "auto",
        "email_language_source": row.email_language_source,
    }


@router.put("/email-preferences")
async def update_email_preferences(payload: EmailLanguagePreferenceIn, request: Request, user: CurrentUser, db: DbSession):
    if not user.email or not (user.is_email_verified or user.google_sub):
        raise BadRequestError("Email preferences are unavailable", code="email_preferences_unavailable")
    row = await get_preference(db, user.id, create=True)
    country = None
    if payload.email_language == "auto":
        country = await country_for_request(request)
        if country:
            row.email_language = language_for_country(country)
            row.email_language_source = "automatic"
            row.detected_country_code = country
        else:
            # Keep the last successful automatic value, if one exists. A
            # former manual value must not survive after opting back into Auto.
            if row.email_language_source != "automatic" or row.email_language not in {"fa", "en"}:
                row.email_language = "en"
                row.email_language_source = "default"
                row.detected_country_code = None
    else:
        row.email_language = payload.email_language
        row.email_language_source = "manual"
    await db.commit()
    return {
        "eligible": True,
        "email_language": row.email_language if row.email_language_source == "manual" else "auto",
        "email_language_source": row.email_language_source,
        "detected_country_code": row.detected_country_code,
    }
