"""Bounded operational exports. Financial units remain the original ledger currency."""

import csv
from datetime import UTC, date, datetime, time, timedelta
from io import StringIO
from typing import Literal

from fastapi import APIRouter, Query
from fastapi.responses import Response
from sqlalchemy import or_, select

from app.deps import AdminUser, DbSession
from app.exceptions import BadRequestError
from app.models import AuditLog, Order
from app.utils.helpers import dumps

router = APIRouter(prefix="/admin/reports", tags=["reports"])
HEADERS = {
    "en": [
        "Order",
        "Channel",
        "Status",
        "Currency",
        "Subtotal",
        "Shipping",
        "Total",
        "Created UTC",
    ],
    "fa": [
        "سفارش",
        "نوع خرید",
        "وضعیت",
        "ارز",
        "مبلغ کالا",
        "حمل",
        "جمع کل",
        "زمان ثبت UTC",
    ],
    "ar": [
        "الطلب",
        "نوع البيع",
        "الحالة",
        "العملة",
        "المجموع الفرعي",
        "الشحن",
        "الإجمالي",
        "تاريخ التسجيل UTC",
    ],
    "tr": [
        "Sipariş",
        "Satış kanalı",
        "Durum",
        "Para birimi",
        "Ara toplam",
        "Nakliye",
        "Toplam",
        "Oluşturma UTC",
    ],
}


def cell(value):
    value = str(value)
    return (
        "'" + value
        if value.lstrip().startswith(("=", "+", "-", "@", "\t", "\r"))
        else value
    )


@router.get("/orders.csv")
async def export_orders(
    db: DbSession,
    admin: AdminUser,
    language: Literal["fa", "en", "ar", "tr"] = "fa",
    status: str = Query(default="", max_length=40),
    q: str = Query(default="", max_length=120),
    start: date | None = None,
    end: date | None = None,
):
    if end == date.max or (start and end and start > end):
        raise BadRequestError("Invalid date range")
    statement = select(
        Order.order_number,
        Order.channel,
        Order.status,
        Order.currency,
        Order.subtotal,
        Order.shipping_cost,
        Order.total,
        Order.created_at,
    )
    if status:
        statement = statement.where(Order.status == status)
    if q:
        term = "%" + q.strip() + "%"
        statement = statement.where(
            or_(Order.order_number.ilike(term), Order.customer_json.ilike(term))
        )
    if start:
        statement = statement.where(
            Order.created_at >= datetime.combine(start, time.min, UTC)
        )
    if end:
        statement = statement.where(
            Order.created_at < datetime.combine(end + timedelta(days=1), time.min, UTC)
        )
    rows = (
        await db.execute(
            statement.order_by(Order.created_at.desc(), Order.id.desc()).limit(5000)
        )
    ).all()
    output = StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(HEADERS[language])
    for row in rows:
        writer.writerow(
            [
                cell(value.isoformat() if isinstance(value, datetime) else value)
                for value in row
            ]
        )
    db.add(
        AuditLog(
            actor_id=admin.id,
            action="report.orders_export",
            entity_type="report",
            entity_id="orders",
            after_json=dumps(
                {"rows": len(rows), "filtered": bool(q or status or start or end)}
            ),
        )
    )
    await db.commit()
    return Response(
        ("\ufeff" + output.getvalue()).encode("utf-8"),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": 'attachment; filename="orders-' + language + '.csv"',
            "Cache-Control": "private, no-store",
            "X-Content-Type-Options": "nosniff",
        },
    )
