from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    ExportRequest,
    Order,
    PaymentStatus,
    PaymentTransaction,
    ProformaInvoice,
    RefundRecord,
    Ticket,
    WholesaleRequest,
)


async def dashboard_metrics(db: AsyncSession) -> dict:
    paid = PaymentTransaction.status == PaymentStatus.SUCCESS.value
    failed = PaymentTransaction.status.in_(["failed", "cancelled", "mismatch"])
    counts = select(
        select(func.count()).select_from(Order).scalar_subquery().label("orders"),
        select(func.count()).select_from(Order).where(Order.status == "pending_confirmation").scalar_subquery().label("pending_orders"),
        select(func.count()).select_from(WholesaleRequest).where(WholesaleRequest.channel == "wholesale").scalar_subquery().label("wholesale_requests"),
        select(func.count()).select_from(ExportRequest).scalar_subquery().label("export_requests"),
        select(func.count()).select_from(Ticket).where(Ticket.status.in_(["open", "in_progress", "waiting_for_customer"])).scalar_subquery().label("open_tickets"),
        func.count().filter(paid).label("successful_payments"),
        func.count().filter(failed).label("failed_payments"),
    ).select_from(PaymentTransaction)
    for key, states in [("review_queue", ["submitted","under_review","info_requested"]), ("refusals", ["rejected"])]:
        total = sum(select(func.count()).select_from(model).where(model.status.in_(states)).scalar_subquery()
                    for model in (WholesaleRequest, ExportRequest))
        counts = counts.add_columns(total.label(key))
    counts = counts.add_columns(
        func.count().filter(PaymentTransaction.status == "receipt_submitted").label("review_payments"),
        select(func.count()).select_from(RefundRecord).scalar_subquery().label("refunds"),
        select(func.count()).select_from(ProformaInvoice).where(
            ProformaInvoice.status == "issued", ProformaInvoice.valid_until > func.now()
        ).scalar_subquery().label("awaiting_customer"))
    result = dict((await db.execute(counts)).mappings().one())
    grouped = await db.execute(select(Order.status,func.count()).group_by(Order.status))
    stages = dict(grouped.all())
    result["stages"] = {s:stages.get(s,0) for s in ("awaiting_contract","preparing","ready_to_ship","shipped","delivered")}
    totals = await db.execute(select(PaymentTransaction.currency, func.sum(PaymentTransaction.amount))
                              .where(paid).group_by(PaymentTransaction.currency))
    gross = {currency: str(amount) for currency, amount in totals}
    return {**result, "revenue": gross.get("IRR", "0"), "gross_by_currency": gross}
