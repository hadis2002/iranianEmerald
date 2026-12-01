from urllib.parse import urlencode

from app.config import settings


def email_is_configured() -> bool:
    return settings.email_ready


def public_frontend_url(path: str, locale: str | None = None, query: dict[str, str] | None = None) -> str:
    base = settings.frontend_url.rstrip("/")
    loc = (locale or "fa").split("-")[0]
    prefix = "" if loc == "fa" else f"/{loc}"
    if not path.startswith("/"):
        path = f"/{path}"
    url = f"{base}{prefix}{path}"
    if query:
        url = f"{url}?{urlencode(query)}"
    return url
