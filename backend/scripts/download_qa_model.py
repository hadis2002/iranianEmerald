"""Fetch one licensed QA candidate with fixed size/digest; retain the existing model."""

import hashlib
import os
from pathlib import Path
from urllib.request import urlopen

if os.environ.get("APP_ENV") != "test":
    raise RuntimeError("QA only")
root = Path("/models")
if not root.is_dir():
    raise RuntimeError("Explicit model cache mount required")
name = "qwen3-4b-instruct-2507-q4_k_m.gguf"
expected = "5f9aafd13452cac6486fe42eae016debb8a4d9f6a2cb13724ca8a172a4065296"
size = 2_497_279_040
target = root / name
if target.exists():
    with target.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    if target.stat().st_size != size or digest != expected:
        raise RuntimeError("Existing candidate checksum mismatch; file preserved")
    print("Verified existing candidate", flush=True)
else:
    temporary = root / (name + ".partial")
    digest = hashlib.sha256()
    received = 0
    url = (
        "https://huggingface.co/LaksKodi/Qwen3-4B-Instruct-2507-GGUF/resolve/main/"
        + name
    )
    with urlopen(url, timeout=60) as response, temporary.open("wb") as output:
        while chunk := response.read(1024 * 1024):
            received += len(chunk)
            if received > size:
                raise RuntimeError("Unexpected model size")
            digest.update(chunk)
            output.write(chunk)
            if received % (128 * 1024 * 1024) == 0:
                print(f"Downloaded {received}/{size}", flush=True)
    if received != size or digest.hexdigest() != expected:
        raise RuntimeError("Candidate verification failed; original model untouched")
    temporary.rename(target)
    print("Candidate size and SHA-256 verified", flush=True)
