"""Private PDF downloads, generated once from transaction snapshots and retained."""

import asyncio
import hashlib
import re
from typing import Literal

from fastapi import APIRouter, Query
from fastapi.responses import Response
from sqlalchemy import select

from app.deps import CurrentUser, DbSession
from app.exceptions import BadRequestError, NotFoundError
from app.models import GeneratedDocument, ProformaInvoice, RefundRecord
from app.services.pdf_renderer import render
from app.services.settlement import locked_order
from app.utils.helpers import dumps, loads

router = APIRouter(tags=["document-pdf"])
Language = Literal["fa", "en", "ar", "tr"]


def private(row, user):
    if user.role != "admin" and (not row.user_id or row.user_id != user.id):
        raise NotFoundError()


async def download(db, payload, source_id, language):
    row = await db.scalar(
        select(GeneratedDocument).where(
            GeneratedDocument.kind == payload["kind"],
            GeneratedDocument.source_id == source_id,
            GeneratedDocument.language == language,
            GeneratedDocument.revision == payload["revision"],
        )
    )
    if not row:
        data = await asyncio.to_thread(render, payload, language)
        row = GeneratedDocument(
            kind=payload["kind"],
            source_id=source_id,
            language=language,
            revision=payload["revision"],
            number=payload["number"],
            snapshot_json=dumps(payload),
            content=data,
            digest=hashlib.sha256(data).hexdigest(),
        )
        db.add(row)
        await db.commit()
    else:
        data = await db.scalar(
            select(GeneratedDocument.content).where(GeneratedDocument.id == row.id)
        )
    filename = re.sub(r"[^A-Za-z0-9_.-]", "_", row.number) + "-" + language + ".pdf"
    return Response(
        data,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "private, no-store",
            "ETag": '"' + row.digest + '"',
        },
    )


@router.get("/invoices/{invoice_id}/pdf")
async def invoice_pdf(
    invoice_id: str, db: DbSession, user: CurrentUser, language: Language = "fa"
):
    invoice = await db.scalar(
        select(ProformaInvoice)
        .where(ProformaInvoice.id == invoice_id)
        .with_for_update()
    )
    if not invoice:
        raise NotFoundError()
    private(invoice, user)
    details = loads(invoice.details_json, {})
    payload = {
        "kind": ("commercial" if invoice.kind == "export" else "invoice")
        if invoice.status == "final"
        else "proforma",
        "number": invoice.number,
        "revision": invoice.version,
        "date": invoice.created_at.date().isoformat(),
        "seller": details.get("seller"),
        "buyer": {**(details.get("address") or {}), **loads(invoice.customer_json, {})},
        "items": loads(invoice.items_json, []),
        "order": details.get("order"),
        "currency": invoice.currency,
        "subtotal": str(invoice.subtotal),
        "shipping": str(invoice.shipping),
        "additional_costs": str(invoice.additional_costs),
        "total": str(invoice.total),
        "incoterm": details.get("incoterm"),
        "named_place": details.get("named_place"),
        "terms": details.get("terms"),
        "notes": invoice.notes,
    }
    return await download(db, payload, invoice.id, language)


@router.get("/orders/{order_id}/pdf/{kind}")
async def order_pdf(
    order_id: str,
    kind: Literal["contract", "packing", "payment_receipt", "refund_receipt"],
    db: DbSession,
    user: CurrentUser,
    language: Language = "fa",
    revision: int | None = Query(default=None, ge=1),
    reference: str | None = Query(default=None, max_length=80),
):
    order = await locked_order(db, order_id)
    private(order, user)
    trade = loads(order.trade_json, {})
    payload = {
        "kind": kind,
        "number": "",
        "revision": 1,
        "date": order.created_at.date().isoformat(),
        "seller": trade.get("seller"),
        "buyer": {**loads(order.address_json, {}), **loads(order.customer_json, {})},
        "order": order.order_number,
        "currency": order.currency,
    }
    source_id = order.id
    if kind == "contract":
        versions = [*trade.get("contract_history", []), trade.get("contract", {})]
        contract = (
            next(
                (
                    v
                    for v in versions
                    if v and (revision is None or v["version"] == revision)
                ),
                None,
            )
            if revision
            else trade.get("contract")
        )
        if not contract or contract.get("state") == "draft":
            raise BadRequestError("Issued contract required")
        payload.update(
            {
                k: contract.get(k)
                for k in (
                    "number",
                    "terms",
                    "items",
                    "seller",
                    "buyer",
                    "currency",
                    "total",
                    "incoterm",
                    "named_place",
                )
            }
        )
        payload.update(
            revision=contract["version"],
            date=contract.get("created", payload["date"])[:10],
        )
    elif kind == "packing":
        versions = [*trade.get("previous_packing", []), trade.get("packing", {})]
        index = revision or len(versions)
        if not 1 <= index <= len(versions) or not versions[index - 1]:
            raise NotFoundError()
        packing = versions[index - 1]
        payload["items"] = [
            {
                "quantity": item.quantity,
                "weight_g": item.weight_g,
                "packaging_code": loads(item.product_snapshot_json, {}).get(
                    "packaging_code"
                ),
                "packaging_title": loads(item.product_snapshot_json, {}).get(
                    "packaging_title"
                ),
            }
            for item in order.items
        ]
        payload.update(
            {
                k: packing.get(k)
                for k in (
                    "packages",
                    "net_g",
                    "gross_g",
                    "cartons",
                    "dimensions_cm",
                    "materials",
                    "marks",
                )
            }
        )
        payload.update(
            number=f"PL-{order.order_number}-{index}",
            revision=index,
            date=packing.get("created", "")[:10],
        )
    elif kind == "payment_receipt":
        payment = next(
            (
                p
                for p in order.payments
                if p.status == "success" and (not reference or p.id == reference)
            ),
            None,
        )
        if not payment:
            raise NotFoundError()
        source_id = payment.id
        payload.update(
            number="PR-" + payment.id,
            reference=payment.ref_number,
            total=str(payment.amount),
            currency=payment.currency,
            method=payment.provider,
            date=(payment.verified_at or payment.reviewed_at or payment.created_at)
            .date()
            .isoformat(),
        )
    else:
        refunds = (
            await db.scalars(
                select(RefundRecord)
                .where(RefundRecord.order_id == order.id)
                .order_by(RefundRecord.created_at.desc())
            )
        ).all()
        refund = next(
            (
                r
                for r in refunds
                if not reference
                or r.id == reference
                or loads(r.data_json, {}).get("number") == reference
            ),
            None,
        )
        if not refund:
            raise NotFoundError()
        data = loads(refund.data_json, {})
        source_id = refund.id
        payload.update(
            number=data["number"],
            reference=data.get("reference"),
            total=data["amount"],
            currency=data["currency"],
            method=data["method"],
            notes=data["reason"],
            date=data["at"][:10],
        )
    return await download(db, payload, source_id, language)
