"""Local DB-IP Country Lite lookup and atomic updater."""
from __future__ import annotations

import gzip
import ipaddress
import logging
import os
import tempfile
import threading
from datetime import UTC, datetime
from pathlib import Path

import httpx
import maxminddb

from app.config import settings

log = logging.getLogger(__name__)
_lock = threading.RLock()
_reader = None
_reader_mtime: float | None = None


def close_reader() -> None:
    global _reader, _reader_mtime
    with _lock:
        if _reader is not None:
            _reader.close()
        _reader = None
        _reader_mtime = None


def _get_reader():
    global _reader, _reader_mtime
    path = Path(settings.ip_geolocation_db_path)
    try:
        mtime = path.stat().st_mtime
    except OSError:
        return None
    with _lock:
        if _reader is None or _reader_mtime != mtime:
            close_reader()
            try:
                candidate = maxminddb.open_database(str(path))
                candidate.get("8.8.8.8")
                _reader, _reader_mtime = candidate, mtime
            except Exception:  # noqa: BLE001 - Optional local GeoIP failure must never block authentication.
                log.exception("Local GeoIP database is missing or invalid")
                _reader, _reader_mtime = None, None
        return _reader


def lookup_country(ip: str) -> str | None:
    try:
        parsed = ipaddress.ip_address(ip)
    except ValueError:
        return None
    if not parsed.is_global:
        return None
    reader = _get_reader()
    if reader is None:
        return None
    try:
        row = reader.get(str(parsed)) or {}
        code = str(row.get("country", {}).get("iso_code") or row.get("registered_country", {}).get("iso_code") or "").upper()
        return code if len(code) == 2 and code.isalpha() else None
    except Exception:  # noqa: BLE001 - Optional local GeoIP failure must never block authentication.
        log.warning("Local GeoIP lookup failed")
        return None


def database_age_hours() -> float | None:
    try:
        return max(0.0, (datetime.now(UTC).timestamp() - Path(settings.ip_geolocation_db_path).stat().st_mtime) / 3600)
    except OSError:
        return None


async def update_database() -> bool:
    """Download, validate, and atomically replace DB-IP MMDB; preserve last good file."""
    destination = Path(settings.ip_geolocation_db_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(UTC)
    months = [(now.year, now.month)]
    if now.month == 1:
        months.append((now.year - 1, 12))
    else:
        months.append((now.year, now.month - 1))
    for year, month in months:
        url = f"https://download.db-ip.com/free/dbip-country-lite-{year:04d}-{month:02d}.mmdb.gz"
        temp_path: Path | None = None
        try:
            async with httpx.AsyncClient(timeout=90, follow_redirects=True) as client:
                response = await client.get(url)
                response.raise_for_status()
            with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=".mmdb", delete=False) as handle:
                temp_path = Path(handle.name)
                handle.write(gzip.decompress(response.content))
                handle.flush()
                os.fsync(handle.fileno())
            with maxminddb.open_database(str(temp_path)) as candidate:
                sample = candidate.get("8.8.8.8") or {}
                if not (sample.get("country") or sample.get("registered_country")):
                    raise ValueError("MMDB validation lookup failed")
            os.replace(temp_path, destination)
            close_reader()
            (destination.parent / "last-successful-update.txt").write_text(datetime.now(UTC).isoformat(), encoding="utf-8")
            log.info("Local GeoIP database updated atomically")
            return True
        except Exception as exc:  # noqa: BLE001 - Optional local GeoIP failure must never block authentication.
            log.warning("GeoIP database update failed source_month=%04d-%02d error=%s", year, month, type(exc).__name__)
            if temp_path:
                temp_path.unlink(missing_ok=True)
    return False


async def ensure_current_database() -> bool:
    age = database_age_hours()
    if age is not None and age <= settings.ip_geolocation_update_interval_hours:
        return True
    if age is not None:
        log.warning("Local GeoIP database is stale age_hours=%.1f", age)
    if not settings.ip_geolocation_auto_update:
        return age is not None
    return await update_database()
