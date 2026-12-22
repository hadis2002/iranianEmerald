from uuid import uuid4

from tests.conftest import auth_header


async def test_packaging_image_and_measurements_round_trip_four_locales(client):
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    names = {"fa": "بسته تست", "en": "QA package", "ar": "عبوة اختبار", "tr": "Test kutusu"}
    body = {"code": "qa-media-" + uuid4().hex[:8], "title_json": names, "min_weight_g": 250, "max_weight_g": 2000, "allowed_channels": ["retail"], "image": "/media/packaging/economic.jpg.webp", "details": {"net_weight_g": 1000, "tare_g": 100, "gross_weight_g": 1100, "dimensions_cm": "20 x 20 x 5", "units_per_carton": 10}}
    created = await client.post("/api/v1/admin/packaging", headers=admin, json=body)
    assert created.status_code == 200, created.text
    identifier = created.json()["id"]
    for locale, name in names.items():
        result = await client.get("/api/v1/packaging", params={"channel": "retail", "locale": locale})
        row = next(row for row in result.json() if row["id"] == identifier)
        assert row["title"] == name and row["image"] == body["image"]
        assert row["details"]["gross_weight_g"] == 1100
    bad = await client.patch("/api/v1/admin/packaging/" + identifier, headers=admin, json={**body, "image": "https://outside.example.com/tracker.webp"})
    assert bad.status_code == 422
    saved = await client.patch("/api/v1/admin/packaging/" + identifier, headers=admin, json={**body, "image": "/media/packaging/gift.jpg.webp"})
    assert saved.status_code == 200
    rows = (await client.get("/api/v1/admin/packaging", headers=admin)).json()
    assert next(row for row in rows if row["id"] == identifier)["image"].endswith("gift.jpg.webp")
