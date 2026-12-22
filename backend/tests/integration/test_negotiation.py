from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import select

from app.database import SessionLocal
from app.models import NegotiationOffer, WholesaleRequest
from app.utils.helpers import loads
from tests.conftest import auth_header
from tests.evidence import receipt_bytes


async def setup_room(client, *, channel="wholesale", country="IR"):
    buyer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    kind = "export" if channel == "export" else "wholesale"
    who = (
        {"contact_name": "QA"}
        if kind == "export"
        else {"name": "QA", "channel": channel}
    )
    res = await client.post(
        f"/api/v1/{kind}/requests",
        headers=buyer,
        json={
            **who,
            "email": "customer@damghan.com",
            "phone": "09120000000",
            "country": country,
            "city": "QA",
            "company": "QA",
            "address_line": "QA",
            "packaging_code": "bulk" if country == "IR" else "export",
            "weight_g": 5000,
            "quantity": 1,
        },
    )
    assert res.status_code == 200, res.text
    item = res.json()
    res = await client.post(
        f"/api/v1/negotiations/requests/{kind}/{item['id']}", headers=buyer
    )
    assert res.status_code == 200, res.text
    return buyer, admin, item, res.json()


def terms(currency="IRR", **extra):
    return {
        "unit_price": "1200000" if currency == "IRR" else "18.50",
        "currency": currency,
        "shipping": "100",
        "packaging_cost": "20",
        "additional_costs": "0",
        **extra,
    }


async def test_quantity_weight_and_packaging_are_negotiable_and_frozen(client):
    buyer, admin, item, room = await setup_room(client)
    base = "/api/v1/negotiations/" + room["id"]
    line = {"quantity": 2, "weight_g": 6000, "packaging_code": "bulk"}
    invalid = await client.post(
        base + "/offers",
        headers=buyer,
        json={"revision": 0, "terms": terms(), "line": {**line, "weight_g": 0}},
    )
    assert invalid.status_code == 422
    proposed = await client.post(
        base + "/offers",
        headers=buyer,
        json={"revision": 0, "terms": terms(), "line": line},
    )
    assert proposed.status_code == 200, proposed.text
    for revision, actor in [(1, buyer), (2, admin)]:
        response = await client.post(
            base + "/decisions",
            headers=actor,
            json={"revision": revision, "version": 1, "action": "approve"},
        )
        assert response.status_code == 200, response.text
    result = await client.post(
        base + "/proforma", headers=admin, json={"revision": 3, "reviewed": True}
    )
    assert result.status_code == 200, result.text
    doc = result.json()
    assert doc["items"][0]["weight_g"] == 6000 and doc["items"][0]["quantity"] == 2
    assert Decimal(doc["total"]) == Decimal(14400140)
    assert doc["details"]["agreement"]["terms"]["packaging_code"] == "bulk"
    async with SessionLocal() as db:
        saved = await db.get(WholesaleRequest, item["id"])
        assert loads(saved.details_json)["initial_line"]["weight_g"] == 5000
        assert saved.weight_g == 6000 and saved.quantity == 2


@pytest.mark.parametrize(
    "channel,country", [("wholesale", "IR"), ("wholesale", "AE"), ("export", "TR")]
)
async def test_two_party_versions_and_snapshot(client, channel, country):
    buyer, admin, item, room = await setup_room(
        client, channel=channel, country=country
    )
    url = f"/api/v1/negotiations/{room['id']}"
    foreign = country != "IR"
    data = terms(
        "USD" if foreign else "IRR",
        **(
            {
                "incoterm": "CIP",
                "named_place": "QA destination",
                "terms": "Reviewed QA terms",
                "transport_mode": "air",
            }
            if foreign
            else {}
        ),
    )

    async def post(path, body, who=buyer, status=200):
        res = await client.post(url + path, headers=who, json=body)
        assert res.status_code == status, res.text
        return res.json()

    room = await post("/offers", {"revision": 0, "terms": data})
    room = await post("/decisions", {"revision": 1, "version": 1, "action": "approve"})
    await post("/proforma", {"revision": 2, "reviewed": True}, admin, 409)
    room = await post(
        "/offers", {"revision": 2, "terms": {**data, "shipping": "150"}}, admin
    )
    assert room["offers"][0]["buyer_approved_at"] is None
    assert room["offers"][1]["status"] == "superseded"
    await post(
        "/decisions", {"revision": 3, "version": 1, "action": "approve"}, buyer, 409
    )
    room = await post(
        "/decisions", {"revision": 3, "version": 2, "action": "approve"}, admin
    )
    room = await post("/decisions", {"revision": 4, "version": 2, "action": "approve"})
    assert room["offers"][0]["status"] == "agreed"
    # Existing direct admin issuance cannot substitute new financial terms.
    kind = "export" if channel == "export" else "wholesale"
    bad = await client.post(
        f"/api/v1/admin/{kind}/requests/{item['id']}/proforma",
        headers=admin,
        json={**data, "reviewed": True},
    )
    assert bad.status_code == 409, bad.text
    await post("/proforma", {"revision": 5}, admin, 422)
    invoice = await post("/proforma", {"revision": 5, "reviewed": True}, admin)
    assert invoice["details"]["agreement"]["version"] == 2
    assert invoice["details"]["agreement"]["terms"]["shipping"] == "150"
    assert invoice["total"] == room["offers"][0]["terms"]["total"]
    await post("/offers", {"revision": 6, "terms": data}, buyer, 409)
    await post("/proforma", {"revision": 6, "reviewed": True}, admin, 409)


async def test_private_messages_idempotency_files_and_pagination(client):
    buyer, admin, _item, room = await setup_room(client)
    url = f"/api/v1/negotiations/{room['id']}"
    registration = await client.post(
        "/api/v1/auth/register",
        json={
            "email": f"{uuid4()}@example.com",
            "password": "Secret12345",
            "first_name": "Other",
            "last_name": "Buyer",
        },
    )
    other = {"Authorization": "Bearer " + registration.json()["access_token"]}
    assert (await client.get(url, headers=other)).status_code == 404
    assert (await client.get(url)).status_code == 401
    assert (
        await client.get(url, headers={**buyer, "Origin": "https://evil.example"})
    ).status_code == 200
    message = {
        "revision": 0,
        "client_id": uuid4().hex,
        "body": "<script>25 USD / 5 kg</script>",
        "language": "en",
    }
    sent = await client.post(url + "/messages", headers=buyer, json=message)
    assert sent.status_code == 200, sent.text
    retry = await client.post(url + "/messages", headers=buyer, json=message)
    assert retry.json()["id"] == sent.json()["id"]
    assert (
        await client.post(
            url + "/messages", headers=buyer, json={**message, "body": "different"}
        )
    ).status_code == 409
    assert (
        await client.post(
            url + "/messages",
            headers={**buyer, "Origin": "https://evil.example"},
            json=message,
        )
    ).status_code == 403
    attach = await client.post(
        url + "/files",
        headers=admin,
        data={"revision": 1, "client_id": uuid4().hex, "body": "Packaging evidence"},
        files={"file": ("pack.jpg", receipt_bytes(), "image/jpeg")},
    )
    assert attach.status_code == 200, attach.text
    path = url + "/files/" + attach.json()["id"]
    assert (await client.get(path, headers=other)).status_code == 404
    assert (await client.get(path, headers=buyer)).content == receipt_bytes()
    bad = await client.post(
        url + "/files",
        headers=buyer,
        data={"revision": 2, "client_id": uuid4().hex, "body": "bad file"},
        files={"file": ("fake.png", b"not an image", "image/png")},
    )
    assert bad.status_code == 400
    page = (
        await client.get(url + "/messages", headers=buyer, params={"before": 2})
    ).json()
    assert len(page["items"]) == 1 and page["items"][0]["body"] == message["body"]
    assert page["items"][0]["sequence"] == 1
    # Stale mutation cannot overwrite current revision.
    assert (
        await client.post(
            url + "/offers", headers=buyer, json={"revision": 0, "terms": terms()}
        )
    ).status_code == 409


async def test_retail_no_room_and_expired_offer(client):
    buyer, admin, _item, room = await setup_room(client)
    url = f"/api/v1/negotiations/{room['id']}"
    res = await client.post(
        url + "/offers", headers=buyer, json={"revision": 0, "terms": terms()}
    )
    assert res.status_code == 200
    async with SessionLocal() as db:
        offer = await db.scalar(
            select(NegotiationOffer).where(NegotiationOffer.room_id == room["id"])
        )
        offer.expires_at = datetime.now(UTC) - timedelta(seconds=1)
        await db.commit()
    assert (
        await client.post(
            url + "/decisions",
            headers=admin,
            json={"revision": 1, "version": 1, "action": "approve"},
        )
    ).status_code == 409
    assert (await client.get(url, headers=buyer)).json()["offers"][0][
        "status"
    ] == "expired"
    retail = await client.post(
        "/api/v1/wholesale/requests",
        headers=buyer,
        json={
            "name": "QA",
            "channel": "retail",
            "email": "customer@damghan.com",
            "phone": "1",
            "country": "TR",
            "city": "QA",
            "packaging_code": "export",
            "weight_g": 5000,
        },
    )
    assert retail.status_code == 200, retail.text
    assert (
        await client.post(
            "/api/v1/negotiations/requests/wholesale/" + retail.json()["id"],
            headers=buyer,
        )
    ).status_code == 403


@pytest.mark.parametrize(
    "rule",
    ["EXW", "FCA", "CPT", "CIP", "DAP", "DPU", "DDP", "FAS", "FOB", "CFR", "CIF"],
)
def test_incoterms_modes(rule):
    from app.exceptions import BadRequestError
    from app.services.incoterms import validate_transport

    validate_transport(rule, "sea")
    if rule in {"FAS", "FOB", "CFR", "CIF"}:
        with pytest.raises(BadRequestError):
            validate_transport(rule, "air")
        with pytest.raises(BadRequestError):
            validate_transport(rule, None)
    else:
        validate_transport(rule, "air")
