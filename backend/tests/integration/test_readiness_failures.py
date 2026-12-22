from redis.exceptions import ConnectionError as RedisConnectionError


async def test_readiness_fails_closed_without_database(client, monkeypatch):
    import app.main as main

    class Unavailable:
        async def __aenter__(self):
            raise ConnectionError("synthetic-private-database-address")

        async def __aexit__(self, *args):
            return False

    monkeypatch.setattr(main, "SessionLocal", Unavailable)
    response = await client.get("/ready")
    assert response.status_code == 503
    assert response.json() == {"status": "unavailable"}
    assert "private-database" not in response.text
    assert (await client.get("/health")).status_code == 200


async def test_redis_outage_returns_sanitized_retryable_response(client, monkeypatch):
    import app.main as main

    async def unavailable(*args):
        raise RedisConnectionError("synthetic-private-cache-address")

    monkeypatch.setattr(main, "enforce_rate_limit", unavailable)
    response = await client.get("/api/v1/products/damghan-baklava")
    assert response.status_code == 503
    assert response.json()["code"] == "unavailable"
    assert "private-cache" not in response.text
    assert (await client.get("/health")).status_code == 200
