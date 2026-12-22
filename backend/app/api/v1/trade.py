"""Authenticated order documents, manual settlement and refund records."""
import asyncio
from datetime import UTC, datetime, timedelta
from decimal import ROUND_CEILING, Decimal
from pathlib import Path
from typing import Literal

from fastapi import APIRouter, UploadFile
from fastapi.responses import FileResponse, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import undefer

from app.config import settings
from app.deps import AdminUser, CurrentUser, DbSession
from app.exceptions import BadRequestError, ConflictError, ForbiddenError, NotFoundError
from app.models import (
    AuditLog,
    Order,
    OrderDocument,
    PaymentTransaction,
    ProformaInvoice,
    RefundRecord,
    Ticket,
)
from app.services.contracts import ContractAction, change_contract
from app.services.documents import CERTIFICATES, store_document, validate_file
from app.services.notify import emit
from app.services.order_service import serialize_order
from app.services.payment_service import UPLOAD_DIR, flush_proof
from app.services.publications import Strict
from app.services.receiving import receiving
from app.services.settlement import locked_order, payable
from app.utils.helpers import dumps, generate_number, loads, sha256

router = APIRouter(tags=["settlement"])
CONTRACTS = UPLOAD_DIR.parent / "contracts"


class Rate(BaseModel):
    usd_per_coin: Decimal = Field(gt=0, max_digits=20, decimal_places=10)
    source: str = Field(min_length=3, max_length=250)
    minutes: int = Field(ge=1, le=1440)
    precision: int = Field(ge=0, le=10)
    legal_review: Literal[True]


class Proof(BaseModel):
    txid: str = Field(pattern=r"^(0x)?[a-fA-F0-9]{64}$")


class PackingList(BaseModel):
    shipment: str = Field(min_length=1, max_length=80)
    packages: int = Field(gt=0, le=1_000_000)
    cartons: int = Field(ge=0, le=1_000_000)
    gross_g: int = Field(gt=0, le=10_000_000_000)
    dimensions_cm: str = Field(min_length=3, max_length=500)
    materials: str = Field(min_length=2, max_length=500)
    marks: str = Field(min_length=1, max_length=2000)


class Case(Strict):
    action: Literal["request", "approve", "deny", "note"]
    reason: str = Field(min_length=3, max_length=1500)


class Requirements(Strict):
    kinds: list[str] = Field(max_length=7)


class Refund(Strict):
    verified: Literal[True]
    destination_hint: str = Field(min_length=4, max_length=12, pattern=r"^[a-zA-Z0-9]+$")
    network: str | None = Field(default=None, max_length=64)
    memo: str | None = Field(default=None, max_length=800)
    amount: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    reason: str = Field(min_length=3, max_length=500)
    reference: str = Field(pattern=r"^[a-zA-Z0-9-]{4,80}$")


def owner(order, user):
    if user.id != order.user_id:
        raise ForbiddenError()


async def save_change(db, order, user, action, trade, event="OrderStatusChanged"):
    order.trade_json = dumps(trade)
    audit = AuditLog(actor_id=user.id, entity_type="order", entity_id=order.id, action=action,
                     after_json=dumps({"status": order.status, "proforma": trade.get("proforma")}))
    db.add(audit)
    await db.flush()
    await emit(db, event, user_id=order.user_id, user_email=order.guest_email, title=action,
               body=order.order_number, notify_admins=user.role != "admin",
               data={"order": order.order_number, "status": action}, idempotency_key=f"trade:{audit.id}")
    return await serialize_order(order, internal=user.role == "admin")


@router.post("/orders/{order_id}/agreement")
async def agreement(order_id: str, payload: ContractAction, db: DbSession, user: CurrentUser):
    order = await locked_order(db, order_id)
    trade = change_contract(order, user, payload)
    if payload.action == "draft":
        order.trade_json = dumps(trade)
        db.add(AuditLog(actor_id=user.id, entity_type="order", entity_id=order.id, action="contract.draft"))
        await db.commit()
        return await serialize_order(order, internal=True)
    return await save_change(db, order, user, f"contract.{payload.action}", trade)


@router.post("/orders/{order_id}/contract")
async def signed_contract(order_id: str, file: UploadFile, db: DbSession, user: CurrentUser, version: int):
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    await asyncio.to_thread(validate_file, file.filename or "", content, pdf_only=True)
    order = await locked_order(db, order_id)
    trade = loads(order.trade_json, {})
    admin = user.role == "admin"
    if not admin:
        owner(order, user)
    if (order.status != "awaiting_contract" or not trade.get("contract_required")
            or trade.get("contract_status") != ("awaiting_seller" if admin else "awaiting_buyer")
            or (admin and order.user_id == user.id)):
        raise BadRequestError("Contract step unavailable")
    contract = trade.get("contract")
    if not contract or version != contract["version"] or not contract.get("accepted"):
        raise ConflictError("Accepted contract version required")
    role = "seller" if admin else "buyer"
    doc = await store_document(db, order, user, role, "pdf", content)
    trade.setdefault("signatures", {})[role] = doc
    trade["contract_status"] = contract["state"] = "signed" if admin else "awaiting_seller"
    contract[role + "_signature"] = {"document_id": doc["id"], "at": doc["at"], "user_id": user.id}
    if admin:
        order.status = "pending_confirmation"
    return await save_change(db, order, user, f"contract.{role}", trade)


@router.get("/orders/{order_id}/files/{kind}")
async def document(order_id: str, kind: Literal["buyer", "seller", "receipt"], db: DbSession, user: CurrentUser):
    order = await db.get(Order, order_id)
    if not order:
        raise NotFoundError()
    if user.role != "admin":
        owner(order, user)
    if kind == "receipt":
        receipt = await db.scalar(select(PaymentTransaction.receipt_path).where(
            PaymentTransaction.order_id == order.id, PaymentTransaction.receipt_path.is_not(None)
        ).order_by(PaymentTransaction.created_at.desc()).limit(1))
        if not receipt or Path(receipt).resolve().parent != UPLOAD_DIR.resolve():
            raise NotFoundError()
        path = Path(receipt)
    else:
        signature = loads(order.trade_json, {}).get("signatures", {}).get(kind, {})
        if signature.get("id"):
            return await download_document(order_id, signature["id"], db, user)
        digest = signature.get("sha256")
        if not digest:
            raise NotFoundError()
        path = CONTRACTS / order.id / f"{kind}-{digest}.pdf"
    if not path.is_file():
        raise NotFoundError()
    return FileResponse(path, filename=f"{order.order_number}-{kind}{path.suffix}",
                        media_type="application/octet-stream", headers={"X-Content-Type-Options": "nosniff"})


@router.post("/admin/orders/{order_id}/rate")
async def issue_rate(order_id: str, payload: Rate, db: DbSession, admin: AdminUser):
    order = await locked_order(db, order_id)
    trade = await payable(db, order, "crypto")
    now = datetime.now(UTC)
    if any(p.status == "receipt_submitted" for p in order.payments):
        raise ConflictError("Review pending payment")
    if trade.get("crypto"):
        if datetime.fromisoformat(trade["crypto"]["expires"]) > now:
            raise ConflictError("Payment instructions still active")
        trade.setdefault("previous_rates", []).append(trade["crypto"])
    amount = (order.total / payload.usd_per_coin).quantize(Decimal(1).scaleb(-payload.precision), rounding=ROUND_CEILING)
    trade["crypto"] = {**(await receiving(db)).wallet(), "amount": format(amount, "f"), "source": payload.source,
                       "rate": str(payload.usd_per_coin), "issued": now.isoformat(),
                       "expires": (now + timedelta(minutes=payload.minutes)).isoformat()}
    return await save_change(db, order, admin, "payment.instructions", trade)


@router.post("/orders/{order_id}/crypto")
async def submit_crypto(order_id: str, payload: Proof, db: DbSession, user: CurrentUser):
    order = await locked_order(db, order_id)
    owner(order, user)
    trade = await payable(db, order, "crypto")
    crypto = trade.get("crypto")
    if not crypto or datetime.fromisoformat(crypto["expires"]) <= datetime.now(UTC):
        raise BadRequestError("Current payment instructions required")
    txid = payload.txid.removeprefix("0x").lower()
    if any(p.status == "receipt_submitted" for p in order.payments):
        raise ConflictError("Payment awaiting review")
    tx = PaymentTransaction(order_id=order.id, provider="crypto", amount=order.total, currency="USD",
                            proof_key=sha256("tx:" + txid), ref_number=txid,
                            status="receipt_submitted", raw_request=dumps(crypto))
    db.add(tx)
    await flush_proof(db)
    order.payments.append(tx)
    return await save_change(db, order, user, "payment.submitted", trade, "PaymentReceiptSubmitted")


@router.post("/admin/orders/{order_id}/packing")
async def packing_list(order_id: str, payload: PackingList, db: DbSession, admin: AdminUser):
    order = await locked_order(db, order_id)
    trade = loads(order.trade_json, {})
    if order.status != "ready_to_ship" or not trade.get("invoice"):
        raise BadRequestError("Packing list requires a shipment ready for dispatch")
    net_g = sum(item.weight_g * item.quantity for item in order.items)
    values = payload.model_dump()
    if net_g <= 0 or payload.gross_g < net_g or any(
        isinstance(value, str) and not value.strip() for value in values.values()
    ):
        raise BadRequestError("Check shipment weights and package details")
    data = {"order": order.order_number, **values, "net_g": net_g}
    if trade.get('packing') and {key:trade['packing'].get(key) for key in data} == data:
        return await serialize_order(order)
    if trade.get("packing"):
        trade.setdefault("previous_packing", []).append(trade["packing"])
    trade["packing"] = {**data,'created':datetime.now(UTC).isoformat()}
    return await save_change(db, order, admin, "shipment.packing", trade)


@router.post("/admin/orders/{order_id}/refunds")
async def record_refund(order_id: str, payload: Refund, db: DbSession, admin: AdminUser):
    order = await locked_order(db, order_id)
    trade = loads(order.trade_json, {})
    if not any(p.status == "success" for p in order.payments) or not trade.get("invoice"):
        raise BadRequestError("Confirmed payment required")
    refunds = trade.setdefault("refunds", [])
    if any(r["reference"].lower() == payload.reference.lower() for r in refunds):
        raise ConflictError("Refund already recorded")
    refunded = sum(Decimal(r["amount"]) for r in refunds) + payload.amount
    if refunded > order.total or (order.currency == "IRR" and payload.amount % 1):
        raise BadRequestError("Invalid refund amount")
    foreign = order.currency == "USD"
    if foreign and (not payload.network or payload.network != trade.get("crypto", {}).get("network")):
        raise BadRequestError("Verify refund network")
    if not foreign and payload.network:
        raise BadRequestError("Invalid bank refund")
    invoice = await db.scalar(select(ProformaInvoice).where(ProformaInvoice.order_id == order.id).with_for_update())
    if not invoice:
        raise BadRequestError("Invoice not found")
    entry = {**payload.model_dump(mode="json"), "at": datetime.now(UTC).isoformat(),
             "number": generate_number("RF"), "currency": order.currency, "state": "refunded",
             "method": "crypto" if foreign else "bank", "order": order.order_number}
    record = RefundRecord(actor_id=admin.id, order_id=order.id,
                          proof_key=sha256(entry["method"] + ":" + payload.reference.lower()),
                          data_json=dumps(entry))
    db.add(record)
    await flush_proof(db)
    refunds.append({k: v for k,v in entry.items() if k not in {"memo", "destination_hint"}})
    details = loads(invoice.details_json, {})
    details["refunds"] = refunds
    details["net_paid"] = str(order.total - refunded)
    invoice.details_json = dumps(details)
    if refunded == order.total:
        order.status = "refunded"
        if trade.get("cancellation", {}).get("state") in {"requested","refund_due"}:
            trade["cancellation"]["state"] = "approved"
    return await save_change(db, order, admin, "payment.refunded", trade)


@router.post("/orders/{order_id}/case")
async def order_case(order_id: str, payload: Case, db: DbSession, user: CurrentUser):
    order = await locked_order(db, order_id)
    trade = loads(order.trade_json, {})
    if payload.action == "request":
        owner(order, user)
    elif user.role != "admin":
        raise ForbiddenError()
    now = datetime.now(UTC).isoformat()
    if payload.action == "note":
        trade.setdefault("internal_notes", []).append({"message": payload.reason, "at": now, "actor": user.id})
        order.trade_json = dumps(trade)
        db.add(AuditLog(actor_id=user.id, entity_type="order", entity_id=order.id, action="order.note"))
        await db.commit()
        return await serialize_order(order, internal=True)
    if payload.action in {"approve","deny"} and trade.get("cancellation", {}).get("state") != "requested":
        raise ConflictError("No pending request")
    if order.status not in {"pending_confirmation","awaiting_contract","payment_failed","confirmed","preparing","ready_to_ship"}:
        raise BadRequestError("Contact support for this order")
    case = trade.get("cancellation", {})
    if payload.action == "request":
        if case.get("state") in {"requested","refund_due"}:
            raise ConflictError("Cancellation pending")
        if any(tx.status == "receipt_submitted" for tx in order.payments):
            raise ConflictError("Resolve pending payment first")
        if case:
            trade.setdefault("case_history", []).append(case)
        trade["cancellation"] = {"state":"requested", "reason":payload.reason, "at":now}
    else:
        case.update(decision=payload.reason, decided_at=now)
        if payload.action == "deny":
            case["state"] = "denied"
        elif any(tx.status == "success" for tx in order.payments):
            case["state"] = "refund_due"
        else:
            case["state"] = order.status = "cancelled"
            if trade.get("contract"):
                trade["contract_status"] = trade["contract"]["state"] = "cancelled"
    return await save_change(db, order, user, "cancellation." + payload.action, trade)


@router.post("/admin/orders/{order_id}/requirements")
async def requirements(order_id: str, payload: Requirements, db: DbSession, admin: AdminUser):
    order = await locked_order(db, order_id)
    trade = loads(order.trade_json, {})
    if (not trade.get("contract_required") or set(payload.kinds) - set(CERTIFICATES)
            or order.status in {"shipped", "delivered", "refunded", "cancelled"}):
        raise BadRequestError("Invalid document list")
    trade["required_documents"] = sorted(set(payload.kinds))
    return await save_change(db, order, admin, "shipment.requirements", trade)


@router.post("/orders/{order_id}/documents/{kind}")
async def upload_document(order_id: str, kind: str, file: UploadFile, db: DbSession, user: CurrentUser):
    if user.role != "admin" and kind != "complaint":
        raise ForbiddenError()
    if kind not in (*CERTIFICATES, "complaint", "refund"):
        raise BadRequestError("Unsupported document")
    content = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    media = await asyncio.to_thread(validate_file, file.filename or "", content)
    order = await locked_order(db, order_id)
    if user.role != "admin":
        owner(order, user)
    trade = loads(order.trade_json, {})
    if kind in CERTIFICATES and not trade.get("contract_required"):
        raise BadRequestError("Export documents not applicable")
    doc = await store_document(db, order, user, kind, media, content)
    trade.setdefault("documents", []).append(doc)
    return await save_change(db, order, user, "document." + kind, trade)


@router.get("/orders/{order_id}/documents/{document_id}")
async def download_document(order_id: str, document_id: str, db: DbSession, user: CurrentUser):
    order = await db.get(Order, order_id)
    if not order:
        raise NotFoundError()
    if user.role != "admin":
        owner(order, user)
    doc = await db.scalar(select(OrderDocument).options(undefer(OrderDocument.content)).where(
        OrderDocument.id == document_id, OrderDocument.order_id == order_id))
    if not doc:
        raise NotFoundError()
    name = f"{order.order_number}-{doc.kind}-{doc.version}.{doc.media}"
    return Response(doc.content, media_type="application/octet-stream", headers={
        "Content-Disposition": f'attachment; filename="{name}"', "X-Content-Type-Options": "nosniff",
        "Content-Security-Policy": "default-src 'none'; sandbox"})


@router.get("/orders/{order_id}/history")
async def history(order_id: str, db: DbSession, user: CurrentUser):
    order = await db.get(Order, order_id)
    if not order:
        raise NotFoundError()
    if user.role != "admin":
        owner(order, user)
    events = await db.execute(select(AuditLog.created_at, AuditLog.action, AuditLog.after_json)
        .where(AuditLog.entity_type == "order", AuditLog.entity_id == order_id)
        .order_by(AuditLog.created_at, AuditLog.id))
    tickets = await db.execute(select(Ticket.id, Ticket.ticket_number, Ticket.status).where(Ticket.order_id == order_id))
    return {"events": [{"at": at, "action": action, "status": loads(data, {}).get("status")}
                       for at, action, data in events if user.role == "admin" or action not in {"order.note","contract.draft"}],
            "tickets": list(tickets.mappings())}
