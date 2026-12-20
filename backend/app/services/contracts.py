"""The contract references a frozen, accepted proforma. Money is never editable here."""
from datetime import datetime, timezone
from typing import Literal

from pydantic import Field

from app.exceptions import BadRequestError, ConflictError, ForbiddenError
from app.services.publications import Strict
from app.utils.helpers import generate_number, loads


class ContractAction(Strict):
    action: Literal["draft", "issue", "review", "revise", "accept", "reject", "cancel"]
    version: int = Field(ge=1)
    terms: str | None = Field(default=None, min_length=3, max_length=12000)
    note: str | None = Field(default=None, min_length=3, max_length=1500)
    reviewed: bool = False


def initial_contract(pf, trade):
    return {"number": generate_number("CT"), "version": 1, "state": "draft",
            "created": datetime.now(timezone.utc).isoformat(), "proforma": pf.number,
            "terms": trade["terms"], "buyer": loads(pf.customer_json, {}), "seller": trade["seller"],
            "items": loads(pf.items_json, []), "currency": pf.currency, "total": str(pf.total),
            "incoterm": trade["incoterm"], "named_place": trade["named_place"]}


def change_contract(order, user, payload: ContractAction):
    trade = loads(order.trade_json, {})
    contract = trade.get("contract")
    action = payload.action
    if not contract or not trade.get("contract_required") or order.status != "awaiting_contract":
        raise BadRequestError("Contract unavailable")
    if contract["version"] != payload.version:
        raise ConflictError("Contract version changed")
    if action in {"draft","issue","cancel"}:
        if user.role != "admin" or order.user_id == user.id:
            raise ForbiddenError()
    elif order.user_id != user.id:
        raise ForbiddenError()
    state = contract["state"]
    now = datetime.now(timezone.utc).isoformat()
    if action in {"draft","issue"} and state in {"draft","revision_requested"}:
        if state == "revision_requested":
            trade.setdefault("contract_history", []).append({**contract, "state":"superseded"})
            contract = trade["contract"] = {**contract, "version": contract["version"]+1, "created": now}
            for key in ("issued", "reviewed", "note"):
                contract.pop(key, None)
        if payload.terms:
            contract["terms"] = payload.terms
        contract["state"] = "draft"
        if action == "issue":
            if not payload.reviewed:
                raise BadRequestError("Legal review required")
            contract.update(state="issued", issued=now, issued_by=user.id)
            trade["terms"] = contract["terms"]
    elif action == "review" and state == "issued":
        contract.update(state="under_review", reviewed=now)
    elif action == "accept" and state in {"issued","under_review"}:
        contract.update(state="awaiting_buyer", accepted=now, accepted_by=user.id)
    elif action == "revise" and state in {"issued","under_review"} and payload.note:
        contract.update(state="revision_requested", note=payload.note)
    elif action in {"cancel","reject"} and payload.note and (action == "cancel" or state in {"issued","under_review"}):
        contract.update(state="cancelled" if action == "cancel" else "rejected", note=payload.note)
        order.status = "cancelled"
    else:
        raise BadRequestError("Invalid contract action")
    trade["contract_status"] = contract["state"]
    return trade
