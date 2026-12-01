import secrets

from fastapi import APIRouter, Query, Request, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from app.config import settings
from app.deps import CurrentUser, DbSession
from app.exceptions import BadRequestError, ServiceUnavailableError, UnauthorizedError
from app.models import User
from app.utils.cache import cache_delete, cache_get, cache_set
from sqlalchemy import select
from app.schemas.common import ChangePasswordIn, ForgotPasswordIn, LoginIn, ProfileUpdateIn, RegisterIn, ResetPasswordIn, TokenOut
from app.services import auth_service
from app.services import google_oauth
from app.utils.cache import enforce_rate_limit
from app.utils.urls import public_frontend_url

router = APIRouter(prefix="/auth", tags=["auth"])

COOKIE_KW = {
    "httponly": True,
    "samesite": "lax",
    "secure": settings.app_env == "production",
    "path": "/",
}


class RefreshIn(BaseModel):
    refresh_token: str | None = None


class GoogleExchangeIn(BaseModel):
    code: str


def _set_refresh(response: Response, token: str) -> None:
    response.set_cookie("refresh_token", token, max_age=settings.refresh_token_days * 86400, **COOKIE_KW)


@router.post("/register")
async def register(payload: RegisterIn, request: Request, response: Response, db: DbSession):
    await enforce_rate_limit(f"ip:{request.client.host if request.client else 'x'}:register", settings.auth_rate_limit_per_minute)
    tokens = await auth_service.register_user(db, payload, request.client.host if request.client else "unknown")
    _set_refresh(response, tokens.refresh_token)
    return tokens


@router.post("/login")
async def login(payload: LoginIn, request: Request, response: Response, db: DbSession):
    tokens = await auth_service.login_user(
        db,
        payload,
        request.client.host if request.client else "unknown",
        request.headers.get("user-agent"),
    )
    _set_refresh(response, tokens.refresh_token)
    return tokens


@router.post("/refresh")
async def refresh(request: Request, response: Response, db: DbSession, payload: RefreshIn | None = None):
    token = (payload.refresh_token if payload else None) or request.cookies.get("refresh_token")
    if not token:
        raise UnauthorizedError("Refresh token missing")
    tokens = await auth_service.rotate_refresh(db, token, request.client.host if request.client else None)
    _set_refresh(response, tokens.refresh_token)
    return tokens


@router.post("/logout")
async def logout(request: Request, response: Response, db: DbSession, payload: RefreshIn | None = None):
    token = (payload.refresh_token if payload else None) or request.cookies.get("refresh_token")
    await auth_service.revoke_refresh(db, token)
    response.delete_cookie("refresh_token", path="/")
    return {"message": "Signed out", "code": "ok"}


@router.get("/me")
async def me(user: CurrentUser):
    return auth_service.serialize_user(user)


@router.patch("/me")
async def update_me(payload: ProfileUpdateIn, user: CurrentUser, db: DbSession):
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, field, value)
    await db.commit()
    await db.refresh(user)
    return auth_service.serialize_user(user)


@router.post("/change-password")
async def change_password(payload: ChangePasswordIn, user: CurrentUser, db: DbSession):
    await auth_service.change_password(db, user, payload.current_password, payload.new_password)
    return {"message": "Password updated", "code": "ok"}


@router.post("/forgot-password")
async def forgot_password(payload: ForgotPasswordIn, request: Request, db: DbSession):
    await enforce_rate_limit(f"ip:{request.client.host if request.client else 'x'}:forgot", settings.auth_rate_limit_per_minute)
    result = await auth_service.request_password_reset(db, str(payload.email), payload.ttl_seconds)
    data: dict[str, object] = {
        "message": "If an account exists with this email, a password reset link has been sent.",
        "code": "ok",
    }
    if settings.app_env != "production":
        data["email_configured"] = result["email_configured"]
        data["email_sent"] = result["email_sent"]
        data["provider_accepted"] = result["provider_accepted"]
        data["delivery"] = result["delivery"]
        if result["token"] and not result["email_sent"]:
            data["reset_token"] = result["token"]
    return data


@router.post("/reset-password")
async def reset_password(payload: ResetPasswordIn, db: DbSession):
    await auth_service.reset_password(db, payload.token, payload.password)
    return {"message": "Password updated", "code": "ok"}


def _link_token_key(token: str) -> str:
    return f"oauth:link:{token}"


@router.post("/google/link-token")
async def google_link_token(user: CurrentUser):
    if user.google_sub:
        raise BadRequestError("Google is already connected to this account", code="google_already_linked")
    link_token = secrets.token_urlsafe(32)
    await cache_set(_link_token_key(link_token), user.id, ttl=600)
    return {"link_token": link_token, "code": "ok"}


@router.get("/google/start")
async def google_start(
    request: Request,
    locale: str = Query("fa"),
    return_to: str | None = Query(None),
    link_token: str | None = Query(None),
):
    await enforce_rate_limit(
        f"ip:{request.client.host if request.client else 'x'}:google-start",
        settings.auth_rate_limit_per_minute,
    )
    link_user_id: str | None = None
    if link_token:
        link_user_id = await cache_get(_link_token_key(link_token))
        await cache_delete(_link_token_key(link_token))
        if not link_user_id:
            raise BadRequestError("Google link session expired", code="google_link_expired")
    try:
        url = await google_oauth.create_authorization_url(locale=locale, return_to=return_to, link_user_id=link_user_id)
    except ServiceUnavailableError as exc:
        if exc.code == "google_auth_not_configured":
            redirect = public_frontend_url("/login", locale, {"error": "google_auth_not_configured"})
            return RedirectResponse(redirect, status_code=302)
        raise
    return RedirectResponse(url, status_code=302)


@router.get("/google/callback")
async def google_callback(
    request: Request,
    db: DbSession,
    code: str | None = None,
    state: str | None = None,
    error: str | None = None,
):
    locale = "fa"
    if error:
        err = "access_denied" if error == "access_denied" else "google_auth_failed"
        redirect = public_frontend_url("/auth/google/callback", locale, {"error": err})
        return RedirectResponse(redirect, status_code=302)
    try:
        state_data = await google_oauth.pop_oauth_state(state or "")
        locale = (state_data.get("locale") or "fa").split("-")[0]
        profile = await google_oauth.exchange_code_for_profile(code or "", state_data.get("nonce", ""))
        link_user_id = (state_data.get("link_user_id") or "").strip()
        if link_user_id:
            linked_user = await db.scalar(select(User).where(User.id == link_user_id, User.is_active.is_(True)))
            if not linked_user:
                raise UnauthorizedError("Account is not available")
            tokens = await auth_service.link_google_to_user(
                db,
                linked_user,
                google_sub=str(profile["sub"]),
                email=str(profile["email"]),
                ip=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
            )
            locale = linked_user.locale or locale
        else:
            tokens = await auth_service.authenticate_google_user(
                db,
                google_sub=str(profile["sub"]),
                email=str(profile["email"]),
                first_name=str(profile.get("given_name") or ""),
                last_name=str(profile.get("family_name") or ""),
                locale=locale,
                ip=request.client.host if request.client else None,
                user_agent=request.headers.get("user-agent"),
            )
        exchange_code = secrets.token_urlsafe(32)
        await google_oauth.store_exchange_payload(
            exchange_code,
            {"access_token": tokens.access_token, "refresh_token": tokens.refresh_token},
        )
        redirect = public_frontend_url("/auth/google/callback", locale, {"code": exchange_code})
        return RedirectResponse(redirect, status_code=302)
    except Exception as exc:
        from app.exceptions import AppError

        code_name = exc.code if isinstance(exc, AppError) else "google_auth_failed"
        redirect = public_frontend_url("/auth/google/callback", locale, {"error": code_name})
        return RedirectResponse(redirect, status_code=302)


@router.post("/google/exchange")
async def google_exchange(payload: GoogleExchangeIn, request: Request, response: Response, db: DbSession):
    await enforce_rate_limit(
        f"ip:{request.client.host if request.client else 'x'}:google-exchange",
        settings.auth_rate_limit_per_minute,
    )
    data = await google_oauth.pop_exchange_payload(payload.code)
    access = data.get("access_token")
    refresh = data.get("refresh_token")
    if not access or not refresh:
        raise UnauthorizedError("Google sign-in failed", code="google_auth_failed")
    from app.security import decode_token

    try:
        decoded = decode_token(access)
    except ValueError:
        raise UnauthorizedError("Google sign-in failed", code="google_auth_failed") from None
    user = await db.scalar(select(User).where(User.id == decoded.get("sub")))
    if not user:
        raise UnauthorizedError("Google sign-in failed", code="google_auth_failed")
    token_out = TokenOut(
        access_token=access,
        refresh_token=refresh,
        expires_in=settings.access_token_minutes * 60,
        user=auth_service.serialize_user(user),
    )
    _set_refresh(response, refresh)
    return token_out
