"""Bounded read/quote load only; never writes orders or contacts providers."""

import asyncio
import json
import os
import time

import httpx


async def main():
    if os.environ.get("APP_ENV") != "test":
        raise RuntimeError("QA only")
    async with httpx.AsyncClient(base_url="http://api:8000", timeout=15) as client:
        for concurrency, count in ((8, 128), (32, 256)):
            semaphore = asyncio.Semaphore(concurrency)
            durations, failures = [], []

            async def one(index, semaphore=semaphore, failures=failures, durations=durations):
                async with semaphore:
                    started = time.monotonic()
                    try:
                        if index % 2:
                            response = await client.post(
                                "/api/v1/pricing/quote",
                                json={
                                    "channel": "retail",
                                    "items": [
                                        {
                                            "product_slug": "damghan-baklava",
                                            "packaging_code": "economic",
                                            "weight_g": 500,
                                            "quantity": 1,
                                        }
                                    ],
                                },
                            )
                        else:
                            response = await client.get(
                                "/api/v1/products/damghan-baklava?locale=en"
                            )
                        if response.status_code != 200:
                            failures.append(response.status_code)
                    except httpx.HTTPError as exc:
                        failures.append(type(exc).__name__)
                    durations.append((time.monotonic() - started) * 1000)

            started = time.monotonic()
            await asyncio.gather(*(one(index) for index in range(count)))
            elapsed = time.monotonic() - started
            durations.sort()
            print(
                json.dumps(
                    {
                        "concurrency": concurrency,
                        "requests": count,
                        "failures": failures,
                        "seconds": round(elapsed, 2),
                        "rps": round(count / elapsed, 2),
                        "p50_ms": round(durations[int(count * 0.5)], 2),
                        "p95_ms": round(durations[int(count * 0.95)], 2),
                        "p99_ms": round(durations[int(count * 0.99)], 2),
                    }
                ),
                flush=True,
            )
            if failures:
                raise RuntimeError("Load regression failed")


asyncio.run(main())
