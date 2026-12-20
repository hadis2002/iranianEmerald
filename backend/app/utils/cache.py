from __future__ import annotations

import time
from collections import defaultdict
from typing import Any

from app.config import settings
from app.exceptions import RateLimitError


class MemoryStore:
    def __init__(self) -> None:
        self._data: dict[str, tuple[float, str]] = {}
        self._hits: dict[str, list[float]] = defaultdict(list)

    def set(self, key: str, value: str, ttl: int = 3600) -> None:
        self._data[key] = (time.time() + ttl, value)

    def get(self, key: str) -> str | None:
        item = self._data.get(key)
        if not item:
            return None
        expires, value = item
        if expires < time.time():
            self._data.pop(key, None)
            return None
        return value

    def delete(self, key: str) -> None:
        self._data.pop(key, None)

    def hit(self, key: str, limit: int, window: int = 60) -> None:
        now = time.time()
        bucket = [ts for ts in self._hits[key] if now - ts < window]
        if len(bucket) >= limit:
            retry_after = max(1, int(window - (now - bucket[0])))
            raise RateLimitError(retry_after=retry_after)
        bucket.append(now)
        self._hits[key] = bucket


memory_store = MemoryStore()
_redis = None


async def get_redis() -> Any:
    global _redis
    if settings.use_memory_redis:
        return None
    if _redis is None:
        import redis.asyncio as redis

        _redis = redis.from_url(settings.redis_url, decode_responses=True, socket_connect_timeout=2, socket_timeout=2)
    return _redis


async def cache_set(key: str, value: str, ttl: int = 3600) -> None:
    client = await get_redis()
    if client is None:
        memory_store.set(key, value, ttl)
        return
    await client.set(key, value, ex=ttl)


async def cache_get(key: str) -> str | None:
    client = await get_redis()
    if client is None:
        return memory_store.get(key)
    return await client.get(key)


async def cache_delete(key: str) -> None:
    client = await get_redis()
    if client is None:
        memory_store.delete(key)
        return
    await client.delete(key)


async def enforce_rate_limit(key: str, limit: int, window: int = 60) -> None:
    client = await get_redis()
    if client is None:
        memory_store.hit(key, limit, window)
        return
    # Redis 7. Set TTL only once, atomically with the hit, even if a worker disconnects.
    async with client.pipeline(transaction=True) as pipe:
        count, _ = await pipe.incr(key).expire(key, window, nx=True).execute()
    if count > limit:
        ttl = await client.ttl(key)
        raise RateLimitError(retry_after=ttl if ttl and ttl > 0 else window)
