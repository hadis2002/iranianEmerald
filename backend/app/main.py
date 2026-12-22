import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.api.v1 import api_router
from app.config import settings
from app.database import SessionLocal, init_db
from app.exceptions import AppError
from app.notifications.geoip import database_age_hours
from app.seed import refresh_brand_content, refresh_tracking_faq, seed_if_empty
from app.utils.cache import enforce_rate_limit, get_redis

log = logging.getLogger(__name__)


def _validate_runtime_config() -> None:
    frontend = settings.frontend_url.lower()
    if settings.app_env == "production" and (
        settings.app_debug or not frontend.startswith("https://")
        or len(settings.jwt_secret) < 32 or len(settings.secret_key) < 32
        or settings.secret_key == settings.jwt_secret
    ):
        raise RuntimeError("Check HTTPS, debug mode and independent production secrets")
    if settings.app_env == "production" and ("localhost" in frontend or "127.0.0.1" in frontend):
        log.error("FRONTEND_URL must be the public HTTPS origin in production")
        raise RuntimeError("FRONTEND_URL must not be localhost when APP_ENV=production")
    if not settings.google_oauth_configured:
        log.warning(
            "Google OAuth is not configured — set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET (redirect: %s)",
            settings.resolved_google_redirect_uri,
        )
    else:
        log.info("Google OAuth ready (redirect: %s)", settings.resolved_google_redirect_uri)
    if not settings.email_enabled:
        log.warning("Email delivery is disabled (EMAIL_ENABLED=false)")
        if settings.app_env == "production":
            log.error("Forgot-password email cannot be sent until EMAIL_ENABLED=true and a provider is configured")
    else:
        errors = settings.email_config_errors()
        if errors:
            log.error("Email is enabled but misconfigured: %s", "; ".join(errors))
            if settings.app_env == "production":
                raise RuntimeError("EMAIL_ENABLED=true but the email provider is not ready")
        else:
            log.info("Email delivery ready via %s", settings.resolved_email_provider)
    if not settings.sms_enabled:
        return
    sms_errors = settings.sms_config_errors()
    if sms_errors:
        log.error("SMS is not ready: %s", "; ".join(sms_errors))
        if settings.app_env == "production":
            raise RuntimeError("Production SMS provider is not ready")
    else:
        log.info("SMS delivery ready via %s", settings.sms_provider)


@asynccontextmanager
async def lifespan(_: FastAPI):
    _validate_runtime_config()
    if settings.app_env != "production":
        await init_db()
        async with SessionLocal() as session:
            await seed_if_empty(session)
            await refresh_brand_content(session)
            await refresh_tracking_faq(session)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan, docs_url="/api/docs", redoc_url=None)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1):\d+" if settings.app_env != "production" else None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def rate_and_errors(request: Request, call_next):
    client = request.client.host if request.client else "unknown"
    try:
        if request.method != "OPTIONS" and request.url.path.startswith("/api/"):
            await enforce_rate_limit(f"ip:{client}:global", settings.rate_limit_per_minute)
        response = await call_next(request)
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "private, no-store"
        return response
    except RedisError as exc:
        log.error("Redis unavailable: %s", type(exc).__name__)
        return JSONResponse(status_code=503, content={"code": "unavailable", "message": "Service unavailable.", "details": {}})
    except AppError as exc:
        return JSONResponse(status_code=exc.status_code, content=exc.detail, headers=exc.headers)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError):
    return JSONResponse(status_code=exc.status_code, content=exc.detail, headers=exc.headers)


def _validation_fields(errors: list) -> dict[str, str]:
    fields: dict[str, str] = {}
    for item in errors:
        loc = [str(part) for part in item.get("loc", ()) if part not in {"body", "query", "path"}]
        name = loc[-1] if loc else "form"
        msg = str(item.get("msg", "Invalid value"))
        if name in {"password", "new_password"} and "letters and numbers" in msg.lower():
            msg = "Password must include letters and numbers"
        fields[name] = msg
    return fields


@app.exception_handler(RequestValidationError)
async def validation_handler(_: Request, exc: RequestValidationError):
    fields = _validation_fields(exc.errors())
    first = next(iter(fields.items()), ("form", "Please check the submitted information."))
    return JSONResponse(
        status_code=422,
        content={
            "code": "validation_error",
            "message": f"{first[0]}: {first[1]}",
            "details": {"fields": fields, "field": first[0]},
        },
    )


@app.exception_handler(SQLAlchemyError)
async def db_handler(_: Request, exc: SQLAlchemyError):
    log.error("Database request failed: %s", type(exc).__name__)
    return JSONResponse(status_code=503, content={"code": "unavailable", "message": "The service is temporarily unavailable.", "details": {}})


@app.exception_handler(Exception)
async def catch_all(_: Request, __: Exception):
    return JSONResponse(status_code=500, content={"code": "server_error", "message": "Something went wrong. Please try again.", "details": {}})


@app.get("/ready")
async def readiness():
    try:
        async with asyncio.timeout(3):
            async with SessionLocal() as db:
                await db.execute(text("SELECT trade_json FROM orders LIMIT 0"))
                await db.execute(text("SELECT proof_key FROM payment_transactions LIMIT 0"))
                await db.execute(text("SELECT order_id, details_json FROM proforma_invoices LIMIT 0"))
                await db.execute(text("SELECT channel, details_json FROM wholesale_requests LIMIT 0"))
                await db.execute(text("SELECT details_json FROM export_requests LIMIT 0"))
                await db.execute(text("SELECT details_json FROM packaging LIMIT 0"))
                await db.execute(text("SELECT version FROM sales_publications LIMIT 0"))
                await db.execute(text("SELECT version FROM order_documents LIMIT 0"))
                await db.execute(text("SELECT id FROM refund_records LIMIT 0"))
                await db.execute(text("SELECT user_id FROM business_profiles LIMIT 0"))
                await db.execute(text("SELECT revision, current_offer FROM negotiation_rooms LIMIT 0"))
                await db.execute(text("SELECT sequence FROM negotiation_messages LIMIT 0"))
                await db.execute(text("SELECT version FROM negotiation_offers LIMIT 0"))
                await db.execute(text("SELECT version FROM collaboration_consents LIMIT 0"))
                await db.execute(text("SELECT status FROM collaboration_jobs LIMIT 0"))
                await db.execute(text("SELECT version FROM collaboration_artifacts LIMIT 0"))
                await db.execute(text("SELECT template_version FROM generated_documents LIMIT 0"))
            redis = await get_redis()
            if redis is not None:
                await redis.ping()
            elif settings.app_env == "production":
                raise RuntimeError("Missing Redis")
    except Exception as exc:  # noqa: BLE001 - Readiness fails closed for every dependency or configuration failure.
        log.warning("Readiness failed: %s", type(exc).__name__)
        return JSONResponse(status_code=503, content={"status": "unavailable"})
    return {"status": "ready"}


@app.get("/health")
async def health():
    payload = {
        "status": "ok",
        "google": {
            "configured": settings.google_oauth_configured,
            "redirect_uri": settings.resolved_google_redirect_uri,
        },
        "email": {
            "enabled": settings.email_enabled,
            "ready": settings.email_ready,
            "provider": settings.resolved_email_provider,
            "mailpit": settings.is_local_email_sink,
        },
        "sms": {"enabled": settings.sms_enabled, "ready": settings.sms_ready, "provider": settings.sms_provider},
        "geoip": {
            "provider": settings.ip_geolocation_provider,
            "database_available": database_age_hours() is not None,
            "database_age_hours": database_age_hours(),
            "external_fallback": settings.ip_geolocation_external_fallback_enabled,
        },
    }
    if settings.app_env != "production":
        payload["email"]["errors"] = settings.email_config_errors()
        payload["sms"]["errors"] = settings.sms_config_errors()
    return payload


app.include_router(api_router, prefix=settings.api_prefix)
