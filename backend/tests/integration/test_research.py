from tests.conftest import auth_header


async def test_research_review_is_private_immutable_and_never_changes_prices(client):
    assert (await client.get("/api/v1/admin/research")).status_code == 401
    admin = await auth_header(client, "admin@damghan.com", "AdminPass123!")
    customer = await auth_header(client, "customer@damghan.com", "CustomerPass123!")
    assert (
        await client.get("/api/v1/admin/research", headers=customer)
    ).status_code == 403
    prices = (await client.get("/api/v1/admin/pricing", headers=admin)).json()
    body = {
        "title": "QA comparison only",
        "subject": "comparison",
        "amount": "123",
        "currency": "IRR",
        "unit": "per_item",
        "observed_on": "2026-01-01",
        "source_url": "https://example.com/qa-reference",
        "notes": "Synthetic QA fixture, not a market price.",
    }
    created = await client.post("/api/v1/admin/research", headers=admin, json=body)
    assert created.status_code == 200, created.text
    row = created.json()
    review = {"revision": 0, "action": "approve", "reviewed": True, "note": "QA review only"}
    approved = await client.post(
        f"/api/v1/admin/research/{row['id']}/review", headers=admin, json=review
    )
    assert approved.status_code == 200, approved.text
    assert approved.json()["status"] == "approved"
    assert approved.json()["amount"] == row["amount"]
    assert (
        await client.post(
            f"/api/v1/admin/research/{row['id']}/review", headers=admin, json=review
        )
    ).status_code == 409
    assert (await client.get("/api/v1/admin/pricing", headers=admin)).json() == prices
    for invalid in (
        {"observed_on": "2099-01-01"},
        {"source_url": "https://user:password@example.com"},
        {"amount": "-1"},
    ):
        assert (
            await client.post(
                "/api/v1/admin/research", headers=admin, json={**body, **invalid}
            )
        ).status_code == 422
