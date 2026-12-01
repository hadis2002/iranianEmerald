from tests.conftest import auth_header


async def test_order_by_number_owner(client):
    headers = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    checkout = await client.post(
        "/api/v1/checkout",
        json={
            "items": [{"product_slug": "damghan-baklava", "packaging_code": "economic", "weight_g": 1000, "quantity": 1}],
            "customer": {"first_name": "Ali", "last_name": "R", "email": "c@x.com", "phone": "09120000000"},
            "address": {"full_name": "Ali", "phone": "09120000000", "country": "IR", "city": "Tehran", "line1": "x"},
            "shipping_code": "iran-standard",
            "guest_email": "c@x.com",
            "idempotency_key": "by-number-api-1",
        },
        headers=headers,
    )
    assert checkout.status_code == 200, checkout.text
    order = checkout.json()
    by_number = await client.get(f"/api/v1/orders/by-number/{order['order_number']}", headers=headers)
    assert by_number.status_code == 200, by_number.text
    assert by_number.json()["id"] == order["id"]
    detail = await client.get(f"/api/v1/orders/{order['id']}", headers=headers)
    assert detail.status_code == 200
    assert detail.json()["order_number"] == order["order_number"]


async def test_order_by_number_forbidden_other_user(client):
    owner = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    checkout = await client.post(
        "/api/v1/checkout",
        json={
            "items": [{"product_slug": "damghan-baklava", "packaging_code": "gift", "weight_g": 500, "quantity": 1}],
            "customer": {"first_name": "A", "email": "owner2@example.com"},
            "address": {"full_name": "A", "phone": "1", "country": "IR", "city": "Yazd", "line1": "1"},
            "shipping_code": "iran-standard",
            "guest_email": "owner2@example.com",
            "idempotency_key": "by-number-api-2",
        },
        headers=owner,
    )
    assert checkout.status_code == 200
    order_number = checkout.json()["order_number"]
    other = await client.post(
        "/api/v1/auth/register",
        json={"email": "other-by-num@example.com", "password": "Secret12345", "first_name": "O", "last_name": "T"},
    )
    assert other.status_code == 200
    other_headers = {"Authorization": f"Bearer {other.json()['access_token']}"}
    denied = await client.get(f"/api/v1/orders/by-number/{order_number}", headers=other_headers)
    assert denied.status_code == 403
    assert denied.json().get("code") == "forbidden"
