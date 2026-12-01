from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    ExportRequest,
    Order,
    PaymentStatus,
    PaymentTransaction,
    Ticket,
    WholesaleRequest,
)


async def dashboard_metrics(db: AsyncSession) -> dict:
    orders = await db.scalar(select(func.count()).select_from(Order)) or 0
    pending = await db.scalar(select(func.count()).select_from(Order).where(Order.status == "pending_confirmation")) or 0
    paid = await db.scalar(select(func.count()).select_from(PaymentTransaction).where(PaymentTransaction.status == PaymentStatus.SUCCESS.value)) or 0
    failed = await db.scalar(select(func.count()).select_from(PaymentTransaction).where(PaymentTransaction.status.in_(["failed", "cancelled", "mismatch"]))) or 0
    revenue = await db.scalar(select(func.coalesce(func.sum(PaymentTransaction.amount), 0)).where(PaymentTransaction.status == PaymentStatus.SUCCESS.value))
    wholesale = await db.scalar(select(func.count()).select_from(WholesaleRequest)) or 0
    export = await db.scalar(select(func.count()).select_from(ExportRequest)) or 0
    open_tickets = await db.scalar(select(func.count()).select_from(Ticket).where(Ticket.status.in_(["open", "in_progress", "waiting_for_customer"]))) or 0
    return {
        "revenue": str(revenue or 0),
        "orders": orders,
        "pending_orders": pending,
        "successful_payments": paid,
        "failed_payments": failed,
        "wholesale_requests": wholesale,
        "export_requests": export,
        "open_tickets": open_tickets,
    }
