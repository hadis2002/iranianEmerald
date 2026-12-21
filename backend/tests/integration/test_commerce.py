from copy import deepcopy
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from types import SimpleNamespace

import pytest

from app.exceptions import BadRequestError
from app.services.documents import validate_file
from app.services.settlement import transition
from app.utils.helpers import dumps
from tests.conftest import auth_header
from tests.evidence import receipt_bytes, sample_pdf


@pytest.mark.parametrize("filename,data", [
    ("bad.png",bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c63606060f80f0001040100a70a5df70000000049454e44ae426082")),
    ("blank.pdf",b"%PDF-1.4 test %%EOF"), ("bad.jpg", b"\xff\xd8\xfftest"),
    ("fake.jpg",sample_pdf()), ("fake.pdf",receipt_bytes()), ("file.html",b"<html>"),
])
def test_malformed_uploads(filename, data):
    with pytest.raises(BadRequestError):
        validate_file(filename, data)


@pytest.mark.parametrize("remaining,transit,allowed", [(2,1,True),(2,2,False),(1,3,False)])
def test_shelf_life(remaining, transit, allowed):
    today = datetime.now(UTC).date()
    from app.schemas.common import StatusIn
    order = SimpleNamespace(status="ready_to_ship",currency="USD",total=Decimal(100),
        payments=[SimpleNamespace(status="success",currency="USD",amount=Decimal(100))],
        trade_json=dumps({"consent":{"remaining_days":remaining,"shelf_days":8}}))
    info = StatusIn(status="shipped", batch="QA", produced_on=today, expires_on=today+timedelta(days=3),
                    tracking_number="test", clearance_checked=True,delivery_date=today+timedelta(days=transit))
    if allowed:
        transition(order,info)
        assert order.status == "shipped"
    else:
        with pytest.raises(BadRequestError):
            transition(order,info)


@pytest.fixture
async def publication_client(client):
    # Version zero is part of the checkout contract. Isolate publication changes from other tests.
    from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

    from app.database import Base, get_db
    from app.main import app
    from app.seed import seed_if_empty
    engine = create_async_engine("sqlite+aiosqlite://")
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with factory() as db:
        await seed_if_empty(db)

    async def session():
        async with factory() as db:
            yield db

    app.dependency_overrides[get_db] = session
    try:
        yield client
    finally:
        app.dependency_overrides.pop(get_db)
        await engine.dispose()


async def test_profile_publication_and_consent(publication_client):
    client = publication_client
    buyer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    base = "/api/v1/"
    path = base + "account/business"
    data = {"entity":"individual","activity":"restaurant","company":"QA restaurant"}
    assert (await client.put(path,headers=buyer,json=data)).status_code == 200
    assert (await client.get(path,headers=buyer)).json()["activity"] == "restaurant"
    assert (await client.get(path,headers=admin)).json()["activity"] == "individual"
    assert (await client.put(path,headers=buyer,json={"entity":"company"})).status_code == 422
    assert (await client.put(path,headers=buyer,json={"activity":"other"})).status_code == 422
    assert (await client.put(path,headers=buyer,json={"role":"admin"})).status_code == 422
    initial = (await client.get(base + "sales/terms")).json()
    current = deepcopy(initial["content"])
    current["minimum_g"]["retail"] = 750
    body = {"content": current, "previous": initial["version"], "reviewed": True}
    url = base + "admin/publications"
    assert (await client.post(url,headers=buyer,json=body)).status_code == 403
    assert (await client.post(url,headers=admin,json={**body,"reviewed":False})).status_code == 422
    published = await client.post(url,headers=admin,json=body)
    assert published.status_code == 200, published.text
    assert (await client.post(url,headers=admin,json=body)).status_code == 409
    assert (await client.get(base+"sales/terms?version=0")).json() == initial
    quote = {"items": [{"packaging_code": "economic","weight_g": 500,"quantity": 1}]}
    assert (await client.post(base+"pricing/quote",json=quote)).status_code == 400
    quote["items"][0]["weight_g"] = 1000
    assert (await client.post(base+"pricing/quote",json=quote)).status_code == 200


async def test_cancel_document_ownership_and_admin_notes(client):
    buyer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    checkout = {"items": [{"packaging_code": "economic","weight_g": 500,"quantity": 1}],
                    "customer": {"email": "customer@damghan.com"}, "shipping_code": "iran-standard",
                    "address": {"full_name": "QA", "phone": "09120000000", "city": "Tehran", "line1": "Test"}}
    order = (await client.post("/api/v1/checkout",headers=buyer,json=checkout)).json()
    path = "/api/v1/orders/" + order["id"]
    case = {"action": "request","reason": "QA cancellation"}
    note = {"action":"note","reason":"Private QA note"}
    assert (await client.post(path+"/case",headers=buyer,json=note)).status_code == 403
    assert (await client.post(path+"/case",headers=admin,json=note)).status_code == 200
    assert "Private QA note" not in (await client.get(path,headers=buyer)).text
    files = {"file":("test.pdf",sample_pdf(),"application/pdf")}
    assert (await client.post(path+"/documents/health",headers=buyer,files=files)).status_code == 403
    upload = await client.post(path+"/documents/complaint",headers=buyer,files=files)
    assert upload.status_code == 200
    doc = upload.json()["trade"]["documents"][0]
    download = path + "/documents/" + doc["id"]
    assert (await client.get(download)).status_code in (401,403)
    assert (await client.get(download,headers=admin)).content == files["file"][1]
    assert (await client.post(path+"/case",headers=buyer,json=case)).status_code == 200
    assert (await client.post(path+"/case",headers=buyer,json=case)).status_code == 409
    assert (await client.post(path+"/receipt",headers=buyer,files=files,data={"reference":"QA-123"})).status_code == 400
    decision = {"action": "approve","reason": "Accepted"}
    result = await client.post(path+"/case",headers=admin,json=decision)
    assert result.json()["status"] == "cancelled"
    assert (await client.post(path+"/case",headers=admin,json=decision)).status_code == 409


async def test_shipping_scope_and_admin_paging(client):
    payload = {
        "items": [{"packaging_code": "gift", "weight_g": 500, "quantity": 1}],
        "customer": {"first_name": "QA", "email": "qa@example.com"},
        "address": {"full_name": "QA", "phone": "0912", "country": "IR", "city": "Shiraz", "line1": "Lot 1"},
        "shipping_code": "tehran-express", "guest_email": "qa@example.com",
    }
    rejected = await client.post("/api/v1/checkout", json=payload)
    assert rejected.status_code == 400 and rejected.json()["details"]["field"] == "shipping_code"
    headers = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    for path in ("payments", "customers", "wholesale/requests", "export/requests"):
        paged = await client.get("/api/v1/admin/" + path, params={"page": 1, "per_page": 1}, headers=headers)
        assert paged.status_code == 200 and len(paged.json()["items"]) == min(paged.json()["total"], 1)
        assert all("access_token" not in item for item in paged.json()["items"])
        assert (await client.get("/api/v1/admin/" + path, params={"per_page": 101}, headers=headers)).status_code == 422
    for changes in ({"countries": ["bogus"]}, {"min_days": 4, "max_days": 2}, {"base_cost": -1}):
        body = {"code": "invalid", "title_json": {}, "base_cost": 1, "countries": ["IR"], **changes}
        assert (await client.post("/api/v1/admin/shipping", json=body, headers=headers)).status_code == 422


async def test_receiving_role_version_and_public_scope(publication_client):
    client = publication_client
    buyer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    path = "/api/v1/admin/receiving"
    assert (await client.get(path, headers=buyer)).status_code == 403
    initial = (await client.get(path, headers=admin)).json()
    assert initial["version"] == 0
    data = {**initial, "seller": "QA seller", "safety": "QA label", "bank_enabled": False}
    body = {"reviewed": True, "data": data}
    assert (await client.put(path, headers=buyer, json=body)).status_code == 403
    assert (await client.put(path, headers=admin, json={**body, "reviewed": False})).status_code == 422
    assert (await client.put(path, headers=admin, json={**body, "data":{**data, "private_key": "invalid"}})).status_code == 422
    saved = await client.put(path, headers=admin, json=body)
    assert saved.status_code == 200 and saved.json()["version"] == 1
    assert (await client.put(path, headers=admin, json=body)).status_code == 409
    assert (await client.patch("/api/v1/admin/settings/sales-receiving-v1", headers=admin, json={"note":"x"})).status_code == 400
    assert "sales-receiving-v1" not in (await client.get("/api/v1/admin/settings",headers=admin)).text
    public = (await client.get("/api/v1/public-config")).json()
    assert public["bank"] == {} and "address" not in public and public["receiving_version"] == 1


async def test_scheduled_price_does_not_close_current_retail(publication_client):
    client = publication_client
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    path = "/api/v1/admin/pricing"
    cart = {"items": [{"packaging_code": "gift", "weight_g": 500, "quantity": 1}]}
    before = (await client.post("/api/v1/pricing/quote", json=cart)).json()["total"]
    future = (datetime.now(UTC) + timedelta(days=2)).isoformat()
    data = {"amount": "5000000", "currency": "IRR", "channel": "retail", "effective_from": future}
    for adjustment in ({"effective_to": future}, {"amount": "1.25"}):
        rejected = await client.post(path, headers=admin, json={**data, **adjustment})
        assert rejected.status_code == 400
    scheduled = await client.post(path, headers=admin, json=data)
    assert scheduled.status_code == 200 and scheduled.json()["status"] == "scheduled"
    assert (await client.post(path, headers=admin, json=data)).status_code == 409
    assert (await client.post("/api/v1/pricing/quote", json=cart)).json()["total"] == before


async def test_publication_templates_preserve_prior_versions(publication_client):
    client = publication_client
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    path = "/api/v1/sales/terms"
    url = "/api/v1/admin/publications"
    content = (await client.get(path)).json()["content"]
    body = {"content": content, "previous": 0, "reviewed": True}
    invoice = content["templates"]["tr"]["invoice"]
    for invalid in ("<script>", "a" * 121):
        invoice["heading"] = invalid
        assert (await client.post(url, headers=admin, json=body)).status_code == 422
    for previous, text in enumerate(("İlk", "Yeni")):
        invoice["heading"] = text
        body["previous"] = previous
        assert (await client.post(url, headers=admin, json=body)).status_code == 200
    for version, expected in enumerate(("", "İlk", "Yeni")):
        stored = (await client.get(path, params={"version": version})).json()
        assert stored["content"]["templates"]["tr"]["invoice"]["heading"] == expected
