from fastapi import APIRouter, Query
from fastapi.responses import RedirectResponse

from app.config import settings
from app.deps import DbSession
from app.services.order_service import serialize_order
from app.services.payment_service import handle_callback, verify_payment

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/zibal/start/{order_id}")
async def zibal_start(order_id: str, db: DbSession):
    from app.exceptions import BadRequestError
    raise BadRequestError("Gateway disabled")


@router.get("/zibal/callback")
async def zibal_callback(
    db: DbSession,
    trackId: str = Query(...),
    success: str | None = None,
    status: str | None = None,
):
    order = await handle_callback(db, trackId, success, status)
    target = f"{settings.frontend_url}/orders/confirmation?order={order.order_number}&token={order.tracking_token}"
    if order.status == "payment_failed":
        target = f"{settings.frontend_url}/checkout/failed?order={order.order_number}&token={order.tracking_token}"
    return RedirectResponse(target, status_code=302)


@router.post("/zibal/verify")
async def zibal_verify(db: DbSession, trackId: str = Query(...)):
    order = await verify_payment(db, trackId)
    return await serialize_order(order, include_token=True)


@router.post("/zibal/mock-complete")
async def zibal_mock_complete(db: DbSession, trackId: str = Query(...), success: bool = True):
    if not settings.zibal_mock and settings.app_env == "production":
        from app.exceptions import ForbiddenError

        raise ForbiddenError()
    status = "1" if success else "2"
    order = await handle_callback(db, trackId, "1" if success else "0", status)
    return await serialize_order(order, include_token=True)
