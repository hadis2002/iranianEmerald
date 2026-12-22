"""Exercise the real local model with synthetic, non-customer text only."""

import argparse
import asyncio
import json
import time

import httpx

from app.collaboration.worker import generate
from app.config import settings


async def main():
    if settings.app_env != "test" or settings.llama_cpp_url != "http://llama:8080":
        raise RuntimeError("Only the isolated QA model endpoint is accepted")
    source = "Proposed: 5 kg Damghan baklava for 25 USD. FOB Istanbul. Not agreed."
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", action="append")
    args = parser.parse_args()
    cases = (
        [tuple(value.split(":", 1)) for value in args.case]
        if args.case
        else [("translation", lang) for lang in ("fa", "en", "ar", "tr")]
        + [("summary", "en"), ("extraction", "en"), ("draft", "en")]
    )
    candidate = None
    real_client = httpx.AsyncClient

    async def capture(response):
        nonlocal candidate
        await response.aread()
        if response.status_code == 200:
            candidate = (
                response.json()
                .get("choices", [{}])[0]
                .get("message", {})
                .get("content")
            )

    def client(*args, **kwargs):
        kwargs["event_hooks"] = {"response": [capture]}
        return real_client(*args, **kwargs)

    httpx.AsyncClient = client
    results = []
    for kind, language in cases:
        candidate = None
        started = time.monotonic()
        try:
            output = await generate(kind, source, language)
            result = {
                "kind": kind,
                "language": language,
                "status": "schema_passed",
                "output": output,
            }
        except (ValueError, httpx.HTTPError, TimeoutError, RuntimeError) as exc:
            result = {
                "kind": kind,
                "language": language,
                "status": "failed",
                "error": type(exc).__name__,
                "reason": str(exc)[:160],
            }
            if candidate:
                result["rejected_synthetic_candidate"] = candidate[:12000]
        result["seconds"] = round(time.monotonic() - started, 2)
        results.append(result)
        print(json.dumps(result, ensure_ascii=False), flush=True)
    print(
        json.dumps(
            {
                "schema_passed": sum(r["status"] == "schema_passed" for r in results),
                "total": len(results),
                "model": settings.ollama_model,
                "human_language_review_required": True,
            }
        ),
        flush=True,
    )
    if any(r["status"] != "schema_passed" for r in results):
        raise SystemExit(1)


asyncio.run(main())
