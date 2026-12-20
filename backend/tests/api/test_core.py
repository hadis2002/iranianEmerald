from tests.evidence import receipt_bytes
from app.config import settings


async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


async def test_register_login_me_logout(client):
    email = "new.customer@example.com"
    password = "Secret12345"
    register = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "first_name": "Sara", "last_name": "Nouri", "locale": "en"},
    )
    assert register.status_code == 200, register.text
    login = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200
    token = login.json()["access_token"]
    me = await client.get("api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == email
    refresh = login.json()["refresh_token"]
    rotated = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert rotated.status_code == 200
    reused = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert reused.status_code == 401
    logout = await client.post("/api/v1/auth/logout", json={"refresh_token": rotated.json()["refresh_token"]})
    assert logout.status_code == 200


async def test_login_me_logout_for_legacy_seed_user(client):
    login = await client.post("/api/v1/auth/login", json={"email": "customer@damghan.com", "password": "CustomerPass123!"})
    assert login.status_code == 200
    token = login.json()["access_token"]
    me = await client.get("api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "customer@damghan.com"
    refresh = login.json()["refresh_token"]
    rotated = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert rotated.status_code == 200
    reused = await client.post("/api/v1/auth/refresh", json={"refresh_token": refresh})
    assert reused.status_code == 401
    logout = await client.post("/api/v1/auth/logout", json={"refresh_token": rotated.json()["refresh_token"]})
    assert logout.status_code == 200


async def test_invalid_login(client):
    response = await client.post("/api/v1/auth/login", json={"email": "nobody@example.com", "password": "wrongpass1"})
    assert response.status_code == 401
    assert "traceback" not in response.text.lower()


async def test_product_and_packaging(client):
    product = await client.get("/api/v1/products/damghan-baklava?locale=en")
    assert product.status_code == 200
    assert "Baklava" in product.json()["name"]
    packs = await client.get("/api/v1/packaging?channel=retail&locale=en")
    codes = {item["code"] for item in packs.json()}
    assert "gift" in codes
    assert "bulk" not in codes


async def test_server_side_price_quote(client):
    response = await client.post(
        "/api/v1/pricing/quote",
        json={
            "items": [{"product_slug": "damghan-baklava", "packaging_code": "gift", "weight_g": 500, "quantity": 1}],
            "shipping_code": "tehran-express",
            "country": "IR",
            "channel": "retail",
        },
    )
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["currency"] == "IRR"
    assert float(data["total"]) > 0


async def _quote_line(client, weight_g: int, quantity: int = 1, packaging_code: str = "economic"):
    response = await client.post(
        "/api/v1/pricing/quote",
        json={
            "items": [
                {
                    "product_slug": "damghan-baklava",
                    "packaging_code": packaging_code,
                    "weight_g": weight_g,
                    "quantity": quantity,
                }
            ],
            "channel": "retail",
        },
    )
    assert response.status_code == 200, response.text
    return response.json()["items"][0]


async def test_retail_baklava_price_by_weight(client):
    """1,800,000 Toman/kg → line baklava = weight_g * 1800 (economic packaging, no extra)."""
    cases = [
        (250, 450_000),
        (500, 900_000),
        (1000, 1_800_000),
        (1500, 2_700_000),
        (2000, 3_600_000),
        (270, 486_000),
        (750, 1_350_000),
        (1250, 2_250_000),
        (1999, 3_598_200),
    ]
    for weight_g, expected in cases:
        item = await _quote_line(client, weight_g)
        assert float(item["line_total"]) == expected
        assert float(item["unit_price_per_kg"]) == 1_800_000


async def test_retail_package_quantity_doubles_line(client):
    item = await _quote_line(client, 500, quantity=2)
    assert float(item["line_total"]) == 1_800_000


async def test_retail_weight_above_pack_max_rejected(client):
    response = await client.post(
        "/api/v1/pricing/quote",
        json={
            "items": [{"product_slug": "damghan-baklava", "packaging_code": "nowruz", "weight_g": 2001, "quantity": 1}],
            "channel": "retail",
        },
    )
    assert response.status_code == 400


async def test_invalid_packaging_weight(client):
    response = await client.post(
        "/api/v1/pricing/quote",
        json={
            "items": [{"product_slug": "damghan-baklava", "packaging_code": "nowruz", "weight_g": 5000, "quantity": 1}],
            "channel": "retail",
        },
    )
    assert response.status_code == 400


async def test_negative_quantity_rejected(client):
    response = await client.post(
        "/api/v1/pricing/quote",
        json={"items": [{"product_slug": "damghan-baklava", "packaging_code": "gift", "weight_g": 500, "quantity": 0}]},
    )
    assert response.status_code == 422


async def test_retail_checkout_payment_and_guest_track(client):
    checkout = await client.post(
        "/api/v1/checkout",
        json={
            "items": [{"product_slug": "damghan-baklava", "packaging_code": "economic", "weight_g": 1000, "quantity": 1}],
            "customer": {"first_name": "Ali", "last_name": "Rezaei", "email": "ali@example.com", "phone": "09120000000"},
            "address": {
                "full_name": "Ali Rezaei",
                "phone": "09120000000",
                "country": "IR",
                "city": "Tehran",
                "line1": "Valiasr 12",
            },
            "shipping_code": "iran-standard",
            "guest_email": "ali@example.com",
            "idempotency_key": "guest-order-1",
        },
    )
    assert checkout.status_code == 200, checkout.text
    order = checkout.json()
    assert order["tracking_token"]
    assert order["payment"]["provider"] == "card_to_card"
    assert order["bank"]["card_number"]
    receipt = await client.post(
        f"/api/v1/orders/{order['id']}/receipt",
        files={"file": ("receipt.jpg", receipt_bytes(), "image/jpeg")},
        data={"tracking_token": order["tracking_token"], "reference": "TRX-1"},
    )
    assert receipt.status_code == 200, receipt.text
    assert receipt.json()["payments"][0]["status"] == "receipt_submitted"
    assert not ({"address", "customer", "bank", "trade", "tracking_token"} & receipt.json().keys())
    from tests.conftest import auth_header

    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    paid = await client.post(
        f"/api/v1/admin/orders/{order['id']}/receipt/review",
        json={"action": "approve", "received": order["total"], "verified": True},
        headers=admin,
    )
    assert paid.status_code == 200, paid.text
    assert paid.json()["status"] == "confirmed"
    again = await client.post(
        f"/api/v1/admin/orders/{order['id']}/receipt/review",
        json={"action": "approve", "received": order["total"], "verified": True},
        headers=admin,
    )
    assert again.status_code in {200, 400}
    tracked = await client.post(
        "/api/v1/orders/track",
        json={"order_number": order["order_number"], "tracking_token": order["tracking_token"]},
    )
    assert tracked.status_code == 200
    missing = await client.post(
        "/api/v1/orders/track",
        json={"order_number": order["order_number"], "tracking_token": "wrong-token"},
    )
    assert missing.status_code == 404


async def test_failed_payment(client):
    checkout = await client.post(
        "/api/v1/checkout",
        json={
            "items": [{"product_slug": "damghan-baklava", "packaging_code": "gift", "weight_g": 500, "quantity": 1}],
            "customer": {"first_name": "Nima", "email": "nima@example.com"},
            "address": {"full_name": "Nima", "phone": "0912", "country": "IR", "city": "Shiraz", "line1": "Lot 1"},
            "shipping_code": "iran-standard",
            "guest_email": "nima@example.com",
            "idempotency_key": "fail-pay-1",
        },
    )
    order = checkout.json()
    receipt = await client.post(
        f"/api/v1/orders/{order['id']}/receipt",
            files={"file": ("receipt.png", bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c020000000b4944415478da6364f80f00010501012718e3660000000049454e44ae426082"), "image/png")},
        data={"tracking_token": order["tracking_token"], "reference": "TEST-FAIL"},
    )
    assert receipt.status_code == 200, receipt.text
    from tests.conftest import auth_header

    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    failed = await client.post(
        f"/api/v1/admin/orders/{order['id']}/receipt/review",
        json={"action": "reject", "note": "unclear"},
        headers=admin,
    )
    assert failed.status_code == 200, failed.text
    assert failed.json()["status"] == "payment_failed"


async def test_duplicate_checkout_idempotency(client):
    payload = {
        "items": [{"product_slug": "damghan-baklava", "packaging_code": "economic", "weight_g": 500, "quantity": 1}],
        "customer": {"first_name": "Idem", "email": "idem@example.com"},
        "address": {"full_name": "Idem", "phone": "0912", "country": "IR", "city": "Qom", "line1": "A"},
        "shipping_code": "iran-standard",
        "guest_email": "idem@example.com",
        "idempotency_key": "same-key-99",
    }
    first = await client.post("/api/v1/checkout", json=payload)
    second = await client.post("/api/v1/checkout", json=payload)
    assert first.json()["order_number"] == second.json()["order_number"]


async def test_checkout_complete_multipart(client):
    payload = {
        "items": [{"product_slug": "damghan-baklava", "packaging_code": "economic", "weight_g": 500, "quantity": 1}],
        "customer": {"first_name": "Complete", "last_name": "Flow", "email": "complete@example.com", "phone": "09121112222"},
        "address": {
            "full_name": "Complete Flow",
            "phone": "09121112222",
            "country": "IR",
            "city": "Tehran",
            "province": "tehran",
            "postal_code": "1234567890",
            "line1": "Test 1",
        },
        "shipping_code": "iran-standard",
        "guest_email": "complete@example.com",
        "idempotency_key": "complete-multipart-2",
        "terms_version": 0,
    }
    first = await client.post(
        "/api/v1/checkout/complete",
        data={"payload": __import__("json").dumps(payload), "reference": "TEST-12345"},
        files={"receipt": ("receipt.jpg", receipt_bytes(), "image/jpeg")},
    )
    assert first.status_code == 200, first.text
    body = first.json()
    assert body["tracking_token"]
    assert body.get("payments"), first.text
    assert body["payments"][0]["status"] == "receipt_submitted"
    assert body["payments"][0]["has_receipt"] is True
    second = await client.post(
        "/api/v1/checkout/complete",
        data={"payload": __import__("json").dumps(payload), "reference": "TEST-12345"},
        files={"receipt": ("receipt.jpg", receipt_bytes(), "image/jpeg")},
    )
    assert second.status_code == 200, second.text
    assert second.json()["order_number"] == body["order_number"]


async def test_password_reset_roundtrip(client):
    forgot = await client.post("/api/v1/auth/forgot-password", json={"email": "customer@damghan.com"})
    assert forgot.status_code == 200
    token = forgot.json()["reset_token"]
    reset = await client.post("/api/v1/auth/reset-password", json={"token": token, "password": "CustomerPass123!"})
    assert reset.status_code == 200
    login = await client.post("/api/v1/auth/login", json={"email": "customer@damghan.com", "password": "CustomerPass123!"})
    assert login.status_code == 200


async def test_admin_payments_settings_products(client):
    from tests.conftest import auth_header

    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    customer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    denied = await client.get("/api/v1/admin/payments", headers=customer)
    assert denied.status_code == 403
    payments = await client.get("/api/v1/admin/payments", headers=admin)
    assert payments.status_code == 200
    settings_res = await client.get("/api/v1/admin/settings", headers=admin)
    assert settings_res.status_code == 200
    body = settings_res.json()
    assert "telegram_bot_token" not in str(body)
    assert "zibal_mock" in body
    products = await client.get("/api/v1/admin/products", headers=admin)
    assert products.status_code == 200
    assert products.json()[0]["slug"] == "damghan-baklava"
    patched = await client.patch(
        "/api/v1/admin/settings/ops-notes",
        json={"note": "atelier"},
        headers=admin,
    )
    assert patched.status_code == 200


async def test_checkout_exposes_tracking_token_not_raw_id_only(client):
    checkout = await client.post(
        "/api/v1/checkout",
        json={
            "items": [{"product_slug": "damghan-baklava", "packaging_code": "gift", "weight_g": 500, "quantity": 1}],
            "customer": {"first_name": "Track", "last_name": "Guest", "email": "track.guest@example.com", "phone": "0912"},
            "address": {"full_name": "Track Guest", "phone": "0912", "country": "IR", "city": "Tehran", "line1": "A"},
            "shipping_code": "iran-standard",
            "guest_email": "track.guest@example.com",
            "idempotency_key": "track-token-visible-1",
        },
    )
    assert checkout.status_code == 200, checkout.text
    data = checkout.json()
    assert data["order_number"].startswith("DMG")
    assert data["tracking_token"]
    assert data["tracking_token"] != data["id"]
    tracked = await client.post(
        "/api/v1/orders/track",
        json={"order_number": data["order_number"], "tracking_token": data["tracking_token"]},
    )
    assert tracked.status_code == 200
    assert "tracking_token" not in tracked.json()


def test_localized_falls_back_to_site_default_not_english():
    from app.utils.helpers import localized

    payload = {"en": "English", "fa": "فارسی"}
    assert localized(payload, "fa") == "فارسی"
    assert localized(payload, "en") == "English"
    assert localized(payload, "ar") == "فارسی"
    assert localized(payload, "tr") == "فارسی"
    assert localized({"ar": "عربي", "en": "English"}, "ar") == "عربي"


async def test_cms_locale_variants(client):
    en = await client.get("/api/v1/faq?locale=en")
    fa = await client.get("/api/v1/faq?locale=fa")
    ar = await client.get("/api/v1/faq?locale=ar")
    tr = await client.get("/api/v1/faq?locale=tr")
    assert en.status_code == 200
    en_q = {item["question"] for item in en.json()}
    fa_q = {item["question"] for item in fa.json()}
    ar_q = {item["question"] for item in ar.json()}
    tr_q = {item["question"] for item in tr.json()}
    assert en_q != fa_q
    assert ar_q != en_q
    assert tr_q != fa_q


async def test_admin_crud_and_immutable_records(client):
    from tests.conftest import auth_header

    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    customer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    payload = {
        "category": "test",
        "question_json": {"fa": "پرسش آزمایشی", "en": "Test question", "ar": "سؤال تجريبي", "tr": "Test sorusu"},
        "answer_json": {"fa": "پاسخ", "en": "Answer", "ar": "جواب", "tr": "Yanıt"},
        "keywords": ["test"],
        "sort_order": 99,
        "is_active": True,
    }
    denied = await client.post("/api/v1/admin/faq", json=payload, headers=customer)
    assert denied.status_code == 403
    created = await client.post("/api/v1/admin/faq", json=payload, headers=admin)
    assert created.status_code == 200, created.text
    faq_id = created.json()["id"]
    payload["is_active"] = False
    patched = await client.patch(f"/api/v1/admin/faq/{faq_id}", json=payload, headers=admin)
    assert patched.status_code == 200
    public = await client.get("/api/v1/faq?locale=en")
    assert all(item["id"] != faq_id for item in public.json())
    cat = await client.post(
        "/api/v1/admin/categories",
        json={"slug": "tmp-atelier-cat", "title_json": {"fa": "موقت", "en": "Temp", "ar": "مؤقت", "tr": "Geçici"}},
        headers=admin,
    )
    assert cat.status_code == 200
    deleted = await client.delete(f"/api/v1/admin/categories/{cat.json()['id']}", headers=admin)
    assert deleted.status_code == 200
    cats = await client.get("/api/v1/admin/categories", headers=admin)
    heritage = next(c for c in cats.json() if c["slug"] == "heritage")
    blocked = await client.delete(f"/api/v1/admin/categories/{heritage['id']}", headers=admin)
    assert blocked.status_code == 409
    pack = await client.post(
        "/api/v1/admin/packaging",
        json={
            "code": "atelier-box",
            "title_json": {"fa": "جعبه", "en": "Atelier box", "ar": "علبة", "tr": "Kutu"},
            "min_weight_g": 250,
            "max_weight_g": 1000,
            "allowed_channels": ["retail"],
            "extra_price": "0",
        },
        headers=admin,
    )
    assert pack.status_code == 200, pack.text
    payments_delete = await client.delete("/api/v1/admin/payments/anything", headers=admin)
    assert payments_delete.status_code in {404, 405}
    audit_delete = await client.delete("/api/v1/admin/audit-logs/anything", headers=admin)
    assert audit_delete.status_code in {404, 405}
    orders_delete = await client.delete("/api/v1/admin/orders/anything", headers=admin)
    assert orders_delete.status_code in {404, 405}
