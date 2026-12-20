from tests.conftest import auth_header


async def test_wholesale_rfq_quote_revision_accept(client):
    customer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    request = await client.post(
        "/api/v1/wholesale/requests",
        json={
            "name": "Reza",
            "company": "Shirin Co",
            "email": "reza@shirin.co",
            "phone": "021111",
            "country": "IR",
            "city": "Tehran",
            "buyer_type": "distributor",
            "packaging_code": "bulk",
            "weight_g": 8000,
            "quantity": 2,
            "destination": "Tehran warehouse",
        },
        headers=customer,
    )
    assert request.status_code == 200, request.text
    request_id = request.json()["id"]
    quote = await client.post(
        f"/api/v1/admin/wholesale/requests/{request_id}/quotes",
        json={"reviewed": True, "unit_price": "1200000", "discount": "0", "shipping": "500000", "additional_costs": "0", "currency": "IRR", "notes": "Net 7"},
        headers=admin,
    )
    assert quote.status_code == 200, quote.text
    quote_id = quote.json()["id"]
    token = quote.json()["access_token"]
    viewed = await client.get(f"/api/v1/wholesale/quotes/{quote_id}?token={token}")
    assert viewed.status_code == 200
    revision = await client.post(
        f"/api/v1/wholesale/quotes/{quote_id}/revision?token={token}",
        json={"message": "Please reduce shipping"},
    )
    assert revision.json()["status"] == "revision_requested"
    new_version = await client.post(
        f"/api/v1/admin/wholesale/quotes/{quote_id}/versions",
        json={"reviewed": True, "unit_price": "1200000", "discount": "0", "shipping": "250000", "additional_costs": "0", "currency": "IRR"},
        headers=admin,
    )
    assert new_version.status_code == 200, new_version.text
    assert new_version.json()["current_version"] == 2
    assert len(new_version.json()["versions"]) == 2
    accepted = await client.post(f"/api/v1/wholesale/quotes/{quote_id}/accept?terms_version=0&version=2&token={token}")
    assert accepted.status_code == 200, accepted.text
    assert accepted.json()["order"]["channel"] == "wholesale"
    locked = await client.post(f"/api/v1/wholesale/quotes/{quote_id}/accept?terms_version=0&version=2&token={token}")
    assert locked.status_code == 400


async def test_export_rfq_quote_accept(client):
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    request = await client.post(
        "/api/v1/export/requests",
        headers=await auth_header(client, "customer@damghan.com", "CustomerPass123!"),
        json={
            "contact_name": "Elena Rossi",
            "company": "Dolce Roma",
            "email": "elena@dolceroma.it",
            "phone": "+39",
            "country": "IT",
            "city": "Rome",
            "packaging_code": "export",
            "weight_g": 5000,
            "quantity": 4,
            "currency": "USD",
            "destination": "Port of Genoa",
        },
    )
    assert request.status_code == 200, request.text
    quote = await client.post(
        f"/api/v1/admin/export/requests/{request.json()['id']}/quotes",
        json={"reviewed": True, "unit_price": "18.50", "discount": "0", "shipping": "120", "additional_costs": "40", "notes": "labels", "terms": "Test", "incoterm": "FCA", "named_place": "Damghan", "currency": "USD"},
        headers=admin,
    )
    token = quote.json()["access_token"]
    quote_id = quote.json()["id"]
    accepted = await client.post(f"/api/v1/export/quotes/{quote_id}/accept?terms_version=0&version=1&token={token}")
    assert accepted.status_code == 200
    assert accepted.json()["order"]["channel"] == "export"


async def test_unauthorized_quote_access(client):
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    request = await client.post(
        "/api/v1/wholesale/requests",
        json={
            "name": "Hidden",
            "company": "Hidden Co",
            "email": "hidden@co.com",
            "phone": "1",
            "country": "IR",
            "city": "Isfahan",
            "packaging_code": "bulk",
            "weight_g": 5000,
            "quantity": 1,
            "destination": "Isfahan",
        },
    )
    quote = await client.post(
        f"/api/v1/admin/wholesale/requests/{request.json()['id']}/quotes",
        json={"reviewed": True, "unit_price": "1000000", "currency": "IRR"},
        headers=admin,
    )
    stolen = await client.get(f"/api/v1/wholesale/quotes/{quote.json()['id']}")
    assert stolen.status_code == 403


async def test_faq_and_ticket_thread(client):
    ask = await client.post("/api/v1/faq/ask", json={"question": "How do I track my order?", "locale": "en"})
    assert ask.json()["answered"] is True
    unknown = await client.post("/api/v1/faq/ask", json={"question": "zzzz-unknown-topic", "locale": "en"})
    assert unknown.json()["answered"] is False
    customer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    ticket = await client.post(
        "/api/v1/tickets",
        json={"category": "shipping", "subject": "Where is my box", "message": "I need shipping help please"},
        headers=customer,
    )
    reply = await client.post(
        f"/api/v1/admin/tickets/{ticket.json()['id']}/messages",
        json={"body": "We are preparing your parcel today."},
        headers=admin,
    )
    assert any(msg["is_admin"] for msg in reply.json()["messages"])
    customer_reply = await client.post(
        f"/api/v1/tickets/{ticket.json()['id']}/messages",
        json={"body": "Thank you, I will wait."},
        headers=customer,
    )
    assert customer_reply.status_code == 200
    resolved = await client.post(
        f"/api/v1/admin/tickets/{ticket.json()['id']}/status",
        json={"status": "resolved"},
        headers=admin,
    )
    assert resolved.json()["status"] == "resolved"


async def test_register_duplicate_email_is_specific(client):
    payload = {
        "email": "dup.user@example.com",
        "password": "Secret12345",
        "first_name": "Dup",
        "last_name": "User",
    }
    first = await client.post("/api/v1/auth/register", json=payload)
    assert first.status_code == 200, first.text
    second = await client.post("/api/v1/auth/register", json=payload)
    assert second.status_code == 409
    assert second.json()["code"] == "email_taken"


async def test_password_reset_roundtrip(client):
    email = "reset.user@example.com"
    await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "Secret12345", "first_name": "R", "last_name": "U"},
    )
    forgot = await client.post("/api/v1/auth/forgot-password", json={"email": email})
    assert forgot.status_code == 200
    token = forgot.json().get("reset_token")
    assert token
    reset = await client.post("/api/v1/auth/reset-password", json={"token": token, "password": "Newpass123"})
    assert reset.status_code == 200, reset.text
    reused = await client.post("/api/v1/auth/reset-password", json={"token": token, "password": "Newpass124"})
    assert reused.status_code == 400
    assert reused.json()["code"] == "used_reset_token"
    old = await client.post("/api/v1/auth/login", json={"email": email, "password": "Secret12345"})
    assert old.status_code == 401
    login = await client.post("/api/v1/auth/login", json={"email": email, "password": "Newpass123"})
    assert login.status_code == 200
    missing = await client.post("/api/v1/auth/reset-password", json={"token": "deadbeef" * 8, "password": "Newpass125"})
    assert missing.status_code == 400
    assert missing.json()["code"] == "invalid_reset_token"
    expired_req = await client.post("/api/v1/auth/forgot-password", json={"email": email, "ttl_seconds": 0})
    expired_token = expired_req.json().get("reset_token")
    expired = await client.post("/api/v1/auth/reset-password", json={"token": expired_token, "password": "Newpass126"})
    assert expired.status_code == 400
    assert expired.json()["code"] == "expired_reset_token"


async def test_locations_tree(client):
    data = (await client.get("/api/v1/locations?locale=fa")).json()
    iran = next(item for item in data["countries"] if item["code"] == "IR")
    assert iran["provinces"]
    tehran = next(item for item in iran["provinces"] if item["code"] == "tehran")
    assert tehran["cities"]


async def test_wholesale_weight_kg_and_proforma(client):
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    customer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    created = await client.post(
        "/api/v1/wholesale/requests",
        json={
            "name": "Reza",
            "company": "Shirin Co",
            "email": "customer@damghan.com",
            "phone": "021111",
            "country": "IR",
            "province": "tehran",
            "city": "تهران",
            "address_line": "Valiasr 1",
            "packaging_code": "bulk",
            "order_basis": "weight",
            "weight_kg": 8,
            "destination": "Tehran",
        },
        headers=customer,
    )
    assert created.status_code == 200, created.text
    assert created.json()["weight_g"] == 8000
    too_heavy = await client.post(
        "/api/v1/wholesale/requests",
        json={
            "name": "Reza",
            "company": "Shirin Co",
            "email": "reza2@shirin.co",
            "phone": "021111",
            "country": "IR",
            "city": "Tehran",
            "packaging_code": "bulk",
            "order_basis": "weight",
            "weight_kg": 8000,
        },
    )
    assert too_heavy.status_code == 400
    assert too_heavy.json()["code"] == "invalid_weight"
    invoice = await client.post(
        f"/api/v1/admin/wholesale/requests/{created.json()['id']}/proforma",
        json={"reviewed": True, "unit_price": "1800000", "shipping": "100000", "currency": "IRR"},
        headers=admin,
    )
    assert invoice.status_code == 200, invoice.text
    assert invoice.json()["number"].startswith("PF-")
    mine = await client.get("/api/v1/invoices", headers=customer)
    assert mine.status_code == 200
    assert len(mine.json()) >= 1


async def test_cms_and_articles(client):
    home = await client.get("/api/v1/cms/homepage?locale=en")
    assert home.status_code == 200
    articles = await client.get("/api/v1/articles?locale=fa")
    assert len(articles.json()) >= 1
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    dash = await client.get("/api/v1/admin/dashboard", headers=admin)
    assert "orders" in dash.json()
    price = await client.post(
        "/api/v1/admin/pricing",
        json={"amount": "1900000", "currency": "IRR", "channel": "retail", "status": "active", "note": "adjustment"},
        headers=admin,
    )
    assert price.status_code == 200
