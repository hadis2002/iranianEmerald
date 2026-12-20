from tests.conftest import auth_header


async def test_customer_cannot_access_admin(client):
    headers = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    response = await client.get("/api/v1/admin/dashboard", headers=headers)
    assert response.status_code == 403


async def test_invalid_jwt(client):
    response = await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-jwt"})
    assert response.status_code == 401


async def test_idor_orders(client):
    first = await client.post(
        "/api/v1/auth/register",
        json={"email": "owner@example.com", "password": "Secret12345", "first_name": "A", "last_name": "B"},
    )
    owner_token = first.json()["access_token"]
    checkout = await client.post(
        "/api/v1/checkout",
        json={
            "items": [{"product_slug": "damghan-baklava", "packaging_code": "economic", "weight_g": 500, "quantity": 1}],
            "customer": {"first_name": "A", "email": "owner@example.com"},
            "address": {"full_name": "A", "phone": "1", "country": "IR", "city": "Yazd", "line1": "1"},
            "shipping_code": "iran-standard",
            "guest_email": "owner@example.com",
        },
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    order_id = checkout.json()["id"]
    other = await client.post(
        "/api/v1/auth/register",
        json={"email": "intruder@example.com", "password": "Secret12345", "first_name": "X", "last_name": "Y"},
    )
    stolen = await client.get(f"/api/v1/orders/{order_id}", headers={"Authorization": f"Bearer {other.json()['access_token']}"})
    assert stolen.status_code == 403


async def test_idor_tickets(client):
    one = await client.post(
        "/api/v1/auth/register",
        json={"email": "t1@example.com", "password": "Secret12345", "first_name": "T", "last_name": "One"},
    )
    ticket = await client.post(
        "/api/v1/tickets",
        json={"category": "payment", "subject": "Need help", "message": "I cannot complete payment"},
        headers={"Authorization": f"Bearer {one.json()['access_token']}"},
    )
    two = await client.post(
        "/api/v1/auth/register",
        json={"email": "t2@example.com", "password": "Secret12345", "first_name": "T", "last_name": "Two"},
    )
    stolen = await client.get(
        f"/api/v1/tickets/{ticket.json()['id']}",
        headers={"Authorization": f"Bearer {two.json()['access_token']}"},
    )
    assert stolen.status_code == 403


async def test_idor_wholesale_request_and_invoice(client):
    owner = await client.post(
        "/api/v1/auth/register",
        json={"email": "ws-owner@example.com", "password": "Secret12345", "first_name": "W", "last_name": "O"},
    )
    owner_headers = {"Authorization": f"Bearer {owner.json()['access_token']}"}
    created = await client.post(
        "/api/v1/wholesale/requests",
        json={
            "name": "Owner",
            "company": "Own Co",
            "email": "ws-owner@example.com",
            "phone": "0912",
            "country": "IR",
            "province": "tehran",
            "city": "تهران",
            "address_line": "line",
            "packaging_code": "bulk",
            "order_basis": "weight",
            "weight_kg": 8,
            "destination": "Tehran",
        },
        headers=owner_headers,
    )
    assert created.status_code == 200, created.text
    request_id = created.json()["id"]
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    invoice = await client.post(
        f"/api/v1/admin/wholesale/requests/{request_id}/proforma",
        json={"reviewed": True, "unit_price": "1800000", "shipping": "0", "currency": "IRR"},
        headers=admin,
    )
    assert invoice.status_code == 200, invoice.text
    invoice_id = invoice.json()["id"]
    other = await client.post(
        "/api/v1/auth/register",
        json={"email": "ws-intruder@example.com", "password": "Secret12345", "first_name": "X", "last_name": "Y"},
    )
    other_headers = {"Authorization": f"Bearer {other.json()['access_token']}"}
    stolen_req = await client.get(f"/api/v1/wholesale/requests/{request_id}", headers=other_headers)
    assert stolen_req.status_code == 403
    stolen_inv = await client.get(f"/api/v1/invoices/{invoice_id}", headers=other_headers)
    assert stolen_inv.status_code == 403
    listed = await client.get("/api/v1/invoices", headers=other_headers)
    assert listed.status_code == 200
    assert invoice_id not in {item["id"] for item in listed.json()}
    mine = await client.get(f"/api/v1/invoices/{invoice_id}", headers=owner_headers)
    assert mine.status_code == 200


async def test_idor_notifications(client):
    first = await client.post(
        "/api/v1/auth/register",
        json={"email": "note-owner@example.com", "password": "Secret12345", "first_name": "N", "last_name": "O"},
    )
    notes = await client.get(
        "/api/v1/notifications",
        headers={"Authorization": f"Bearer {first.json()['access_token']}"},
    )
    assert notes.status_code == 200
    items = notes.json()["items"]
    if items:
        two = await client.post(
            "/api/v1/auth/register",
            json={"email": "note-intruder@example.com", "password": "Secret12345", "first_name": "N", "last_name": "I"},
        )
        stolen = await client.post(
            f"/api/v1/notifications/{items[0]['id']}/read",
            headers={"Authorization": f"Bearer {two.json()['access_token']}"},
        )
        assert stolen.status_code in {403, 404}


async def test_secrets_not_exposed(client):
    docs = await client.get("/api/docs")
    text = docs.text.lower()
    assert "telegram_bot_token" not in text
    assert settings_secret_not_in_health(await client.get("/health"))


def settings_secret_not_in_health(response):
    body = response.text
    from app.config import settings

    return settings.jwt_secret not in body and settings.zibal_merchant != "" and "AdminPass123!" not in body
