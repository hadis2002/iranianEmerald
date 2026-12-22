from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.config import settings
from app.services.sales import Sale
from tests.conftest import auth_header
from tests.evidence import receipt_bytes, sample_pdf


@pytest.mark.parametrize("channel,country,currency,review,contract", [
    ("retail", "IR", "IRR", False, False),
    ("retail", "TR", "USD", True, False),
    ("wholesale", "IR", "IRR", True, False),
    ("wholesale", "AE", "USD", True, True),
    ("export", "IT", "USD", True, True),
])
def test_matrix(channel, country, currency, review, contract):
    sale = Sale(channel, country)
    assert (sale.currency, sale.review, sale.contract) == (currency, review, contract)


@pytest.mark.parametrize("channel,country,pack", [
    ("retail", "IR", "economic"), ("retail", "TR", "export"),
    ("wholesale", "IR", "bulk"), ("wholesale", "AE", "export"), ("export", "IT", "export"),
])
async def test_sales_flow(client, monkeypatch, channel, country, pack):
    for key, value in {"crypto_enabled": True, "crypto_asset": "TEST", "crypto_network": "sandbox",
                           "crypto_address": "test-only-not-a-real-address", "crypto_confirmations": 3}.items():
        monkeypatch.setattr(settings, key, value)
    buyer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    sale = Sale(channel, country)
    monkeypatch.setattr(settings, "seller_identity", "QA seller")

    async def post(path, body=None, actor=buyer, code=200, **kwargs):
        res = await client.post("/api/v1/" + path, headers=actor, json=body, **kwargs)
        assert res.status_code == code, (path, res.text)
        return res.json()

    identity = {"email": "customer@damghan.com", "phone": "09120000000"}
    line = {"packaging_code": pack, "weight_g": 5000 if sale.review else 500, "quantity": 1}
    if sale.review:
        path = "export" if channel == "export" else "wholesale"
        who = {"contact_name": "QA"} if channel == "export" else {"name": "QA", "channel": channel}
        req = await post(path + "/requests", dict(**who, **identity, **line, country=country,
                                                    city="Test", company="Test", address_line="QA"))
        url = f"admin/{path}/requests/{req['id']}/proforma"
        terms = {"unit_price": "100", "shipping": "20", "packaging_cost": "2", "reviewed": True}
        await post(url, dict(terms, discount=1), admin, 422)
        await post(url, dict(terms, currency="IRR" if sale.foreign else "USD"), admin, 400)
        await post(url, dict(terms, reviewed=False), admin, 400)
        if sale.contract:
            await post(url, terms, admin, 400)
            terms.update(incoterm="DAP", named_place="QA site", terms="Test contract")
        pf = await post(url, terms, admin)
        assert Decimal(pf["total"]) == 522 and pf["status"] == "issued"
        accept = f"{path}/quotes/{pf['quote_id']}/accept"
        await post(accept + "?terms_version=0&version=2", code=409)
        accept += "?terms_version=0&version=1"
        order = (await post(accept))["order"]
        await post(accept, code=400)
        assert order["trade"]["proforma"] == pf["number"]
    else:
        body = {"items": [line], "customer": identity, "shipping_code": "iran-standard",
                    "address": {"full_name": "QA", "phone": identity["phone"], "city": "Tehran", "line1": "Test"}}
        order = await post("checkout", body)
        assert not order["trade"].get("proforma")
    assert order["currency"] == sale.currency and not order["trade"].get("invoice")
    url = f"orders/{order['id']}/"
    manage = "admin/" + url
    await post(manage + "status", {"status": "preparing"}, admin, 400)
    if sale.foreign:
        rate = {"usd_per_coin": "2", "precision": 6, "minutes": 30, "source": "fixture", "legal_review": True}
        await post(manage + "rate", rate, buyer, 403)
        if sale.contract:
            await post(manage + "rate", rate, admin, 400)
            pdf = {"file": ("signed.pdf", sample_pdf(), "application/pdf")}
            await post(url + "contract?version=1", actor=admin, code=400, files=pdf)
            await post(url + "contract?version=1", code=400, files=pdf)
            agreement = url + "agreement"
            await post(agreement, {"action": "issue", "version": 1, "reviewed": True}, buyer, 403)
            await post(agreement, {"action": "issue", "version": 1, "reviewed": True}, admin)
            await post(agreement, {"action": "review", "version": 1})
            await post(agreement, {"action": "accept", "version": 1})
            await post(url + "contract?version=1", files=pdf)
            await post(manage + "rate", rate, admin, 400)
            seller_file = "/api/v1/" + url + "files/seller"
            assert (await client.get(seller_file, headers=buyer)).status_code == 404
            signed = await post(url + "contract?version=1", actor=admin, files=pdf)
            assert signed["trade"]["seller"] == "QA seller"
            assert set(signed["trade"]["signatures"]) == {"buyer", "seller"}
            assert (await client.get(seller_file, headers=buyer)).content == pdf["file"][1]
        instructions = await post(manage + "rate", rate, admin)
        received = instructions["trade"]["crypto"]["amount"]
        assert Decimal(received) == 261
        if channel != "retail":
            await post(url + "crypto", {"txid": "a" * 64}, code=409)
        proof = {"txid": {"retail": "a", "wholesale": "b", "export": "c"}[channel] * 64}
        await post(url + "crypto", proof)
        await post(url + "crypto", proof, code=409)
    else:
        received = order["total"]
        await post(url + "receipt", files={"file": ("test.jpg", receipt_bytes(), "image/jpeg")},
                   data={"reference": "test-" + channel})
    review = {"action": "approve", "received": received, "confirmations": 3, "verified": True}
    await post(manage + "receipt/review", dict(review, received="1"), admin, 400)
    if sale.foreign:
        await post(manage + "receipt/review", dict(review, confirmations=2), admin, 400)
    paid = await post(manage + "receipt/review", review, admin)
    assert paid["status"] == "confirmed"
    again = await post(manage + "receipt/review", review, admin)
    assert again["trade"]["invoice"] == paid["trade"]["invoice"]
    docs = (await client.get("/api/v1/invoices", headers=buyer)).json()
    final = [d for d in docs if d["order_id"] == order["id"]]
    assert final[0]["details"]["seller"] == "QA seller"
    assert len(final) == 1 and final[0]["total"] == paid["total"] and final[0]["status"] == "final"
    for status in ("preparing", "ready_to_ship"):
        await post(manage + "status", {"status": status}, admin)
    manifest = {"shipment": "TEST", "packages": 5, "cartons": 1, "gross_g": 5200,
                    "dimensions_cm": "20x30x40", "materials": "QA", "marks": "TEST-1..5"}
    await post(manage + "packing", manifest, buyer, 403)
    await post(manage + "packing", dict(manifest, gross_g=1), admin, 400)
    packed = await post(manage + "packing", manifest, admin)
    assert packed["trade"]["packing"]["net_g"] == line["weight_g"]
    await post(manage + "status", {"status": "shipped"}, admin, 400)
    await post(manage + "status", {"status": "shipped", "batch": "QA", "tracking_number": "test",
               "produced_on": str(date.today() - timedelta(days=1)), "expires_on": str(date.today() + timedelta(days=2)),
               "clearance_checked": True}, admin)
    await post(manage + "packing", manifest, admin, 400)
    await post(manage + "status", {"status": "delivered"}, admin)
    tracked = await post("orders/track", {"order_number": order["order_number"], "tracking_token": order["tracking_token"]})
    assert tracked["status"] == "delivered"
    assert not ({"customer", "address", "notes", "trade", "bank", "tracking_token"} & tracked.keys())
    assert set(tracked["payments"][0]) == {"provider", "status", "has_receipt"}
    refund = {"amount": order["total"], "reason": "Test refund", "reference": "TEST-" + order["id"],
                  "verified": True, "destination_hint": "1234", "network": "sandbox" if sale.foreign else None}
    refunded = await post(manage + "refunds", refund, admin)
    assert refunded["status"] == "refunded"
    await post(manage + "refunds", refund, admin, 409)
    draft=await client.get('/api/v1/'+url+'reorder',headers=buyer)
    assert draft.status_code==200,draft.text
    assert draft.json()['items'][0]['weight_g']==line['weight_g']
    assert draft.json()['items'][0]['quantity']==1
    assert 'total' not in draft.json() and 'payments' not in draft.json()
    assert (await client.get('/api/v1/'+url+'reorder',headers=admin)).status_code==404
    report='/api/v1/admin/reports/orders.csv?q='+order['order_number']+'&language=fa'
    assert (await client.get(report,headers=buyer)).status_code==403
    csv=await client.get(report,headers=admin)
    assert csv.status_code==200 and order['order_number'] in csv.text
    assert identity['email'] not in csv.text
    # Real PDF endpoints for every sale route, including immutable receipt archives.
    for locale in ('fa','en','ar','tr'):
        endpoint='/api/v1/invoices/'+refunded['trade']['invoice_id']+'/pdf?language='+locale
        document=await client.get(endpoint,headers=buyer)
        assert document.status_code==200 and document.content.startswith(b'%PDF-')
        assert (await client.get(endpoint,headers=admin)).content==document.content
        assert (await client.get(endpoint)).status_code==401
    for kind in ['packing','payment_receipt','refund_receipt']+(['contract'] if sale.contract else []):
        endpoint='/api/v1/'+url+'pdf/'+kind
        document=await client.get(endpoint,headers=buyer)
        assert document.status_code==200 and document.content.startswith(b'%PDF-'),document.text[:180]
        assert (await client.get(endpoint,headers=buyer)).content==document.content
