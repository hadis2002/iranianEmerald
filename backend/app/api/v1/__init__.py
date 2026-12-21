from fastapi import APIRouter

from app.api.v1 import (
    account,
    admin,
    auth,
    b2b,
    catalog,
    commerce,
    content,
    misc,
    negotiation,
    orders,
    payments,
    trade,
)

api_router = APIRouter()
from app.api.v1 import collaboration
api_router.include_router(collaboration.router)
api_router.include_router(negotiation.router)
api_router.include_router(negotiation.socket_router)
api_router.include_router(auth.router)
api_router.include_router(account.router)
api_router.include_router(commerce.router)
api_router.include_router(catalog.router)
api_router.include_router(orders.router)
api_router.include_router(trade.router)
api_router.include_router(payments.router)
api_router.include_router(b2b.wholesale_router)
api_router.include_router(b2b.export_router)
api_router.include_router(content.router)
api_router.include_router(misc.router)
api_router.include_router(admin.router)
