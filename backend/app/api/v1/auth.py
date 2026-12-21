import secrets
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Query, Request, Response
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from sqlalchemy import select

from app.config import settings
from app.deps import CurrentUser, DbSession
from app.exceptions import (
    BadRequestError,
    ConflictError,
    ServiceUnavailableError,
    UnauthorizedError,
)
from app.models import OtpChallenge, RefreshToken, User
from app.notifications.email import EmailDeliveryError, email_service
from app.notifications.language import (
    otp_language_choice,
    persist_authenticated_language,
    resolve_auth_language,
)
from app.notifications.sms import SmsDeliveryError, sms_service
from app.notifications.templates import render_otp_email
from app.schemas.common import (
    ChangePasswordIn,
    ForgotPasswordIn,
    LoginIn,
    OtpCompleteProfileIn,
    OtpRequestIn,
    OtpVerifyIn,
    PendingIdentityIn,
    ProfileUpdateIn,
    RegisterIn,
    ResetPasswordIn,
    TokenOut,
)
from app.services import auth_service, google_oauth
from app.utils.cache import cache_delete, cache_get, cache_set, enforce_rate_limit
from app.utils.helpers import (
    dumps,
    loads,
    normalize_email,
    normalize_iran_phone,
    sha256,
)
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


def _registration_key(token: str) -> str:
    return f"auth:registration:{token}"


def _pending_identity_key(token: str) -> str:
    return f"auth:pending-identity:{token}"


def _otp_language_key(destination: str) -> str:
    return f"auth:email-language:{sha256(destination)}"


def _otp_challenge_language_key(challenge_id: str) -> str:
    return f"auth:email-language:challenge:{challenge_id}"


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
    user = await db.scalar(select(User).where(User.email == normalize_email(str(payload.email))))
    if user:
        language, source, country = await resolve_auth_language(db, user.email, request)
        await persist_authenticated_language(db, user, language, source, country)
        await db.commit()
    _set_refresh(response, tokens.refresh_token)
    return tokens


@router.post("/otp/request")
async def request_otp(payload: OtpRequestIn, request: Request, db: DbSession):
    ip = request.client.host if request.client else "unknown"
    destination = payload.destination.strip()
    try:
        destination = normalize_iran_phone(destination) if payload.channel == "phone" else normalize_email(destination)
    except ValueError:
        raise BadRequestError("Enter a valid Iranian mobile number", code="invalid_phone", details={"field": "destination"}) from None
    await enforce_rate_limit(f"otp:ip:{ip}:{payload.purpose}", 20, window=600)
    await enforce_rate_limit(f"otp:destination:{destination}:{payload.purpose}", 5, window=3600)
    await enforce_rate_limit(f"otp:cooldown:{destination}:{payload.purpose}", 1, window=60)
    email_language, language_source, detected_country = "en", "default", None
    if payload.channel == "email":
        resolved = await resolve_auth_language(db, destination, request)
        cached_language = loads(await cache_get(_otp_language_key(destination)), {})
        email_language, language_source, detected_country = otp_language_choice(resolved, cached_language)
        # Refresh the cache whenever this request produced a real answer. A
        # cached value is only a fallback for a failed lookup, so a new IP (for
        # example after switching VPN) always wins on the next OTP request.
        if language_source in {"manual", "automatic"}:
            await cache_set(
                _otp_language_key(destination),
                dumps({"language": email_language, "source": language_source, "country": detected_country}),
                ttl=600,
            )
    code = f"{secrets.randbelow(1_000_000):06d}"
    ttl = 120 if payload.channel == "phone" else 600
    challenge = OtpChallenge(
        destination=destination,
        channel=payload.channel,
        purpose=payload.purpose,
        code_hash=sha256(code),
        expires_at=datetime.now(UTC) + timedelta(seconds=ttl),
        ip_address=ip,
    )
    db.add(challenge)
    await db.commit()
    if payload.channel == "email":
        await cache_set(
            _otp_challenge_language_key(challenge.id),
            dumps({"language": email_language, "source": language_source, "country": detected_country}),
            ttl=ttl,
        )
    delivered = False
    development_code: str | None = None
    try:
        if payload.channel == "phone":
            result = await sms_service.send_otp(destination, code)
            delivered = result.accepted
            development_code = result.development_code
        else:
            subject, text, html = render_otp_email(code, email_language, expires_minutes=ttl // 60)
            delivered = await email_service.send(destination, subject, text, html)
    except (EmailDeliveryError, SmsDeliveryError):
        delivered = False
    if not delivered:
        code_name = "sms_delivery_unavailable" if payload.channel == "phone" else "email_delivery_unavailable"
        raise ServiceUnavailableError("Verification delivery is currently unavailable", code=code_name)
    result: dict[str, object] = {
        "challenge_id": challenge.id,
        "expires_in": ttl,
        "resend_after": 60,
        "delivery": "development" if development_code else payload.channel,
    }
    if settings.app_env != "production" and development_code:
        result["development_code"] = development_code
    return result


@router.post("/otp/verify")
async def verify_otp(payload: OtpVerifyIn, request: Request, response: Response, db: DbSession):
    challenge = await db.scalar(select(OtpChallenge).where(OtpChallenge.id == payload.challenge_id))
    now = datetime.now(UTC)
    if not challenge or challenge.consumed_at or challenge.expires_at.replace(tzinfo=UTC) < now:
        raise UnauthorizedError("Verification challenge is invalid or expired", code="otp_expired")
    if challenge.attempts >= 5:
        raise UnauthorizedError("Verification challenge is locked", code="otp_attempts_exceeded")
    challenge.attempts += 1
    if challenge.code_hash != sha256(payload.code):
        await db.commit()
        raise UnauthorizedError("Verification code is incorrect", code="otp_invalid")
    challenge.consumed_at = now
    language_meta = (
        loads(await cache_get(_otp_challenge_language_key(challenge.id)), {})
        or loads(await cache_get(_otp_language_key(challenge.destination)), {})
    ) if challenge.channel == "email" else {}
    if challenge.purpose == "link_identity":
        pending_token = secrets.token_urlsafe(32)
        identity = {"channel": challenge.channel, "destination": challenge.destination, **language_meta}
        await cache_set(_pending_identity_key(pending_token), dumps(identity), ttl=600)
        await db.commit()
        return {"status": "identity_verified", "pending_token": pending_token, "identity": identity}
    user = await db.scalar(
        select(User).where(User.email == challenge.destination)
        if challenge.channel == "email"
        else select(User).where(User.phone == challenge.destination)
    )
    if user:
        if challenge.channel == "email":
            user.is_email_verified = True
        else:
            user.is_phone_verified = True
        if challenge.channel == "email":
            await persist_authenticated_language(
                db,
                user,
                language_meta.get("language", "en"),
                language_meta.get("source", "default"),
                language_meta.get("country"),
            )
        tokens = await auth_service.issue_tokens(
            db,
            user,
            ip=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        await db.commit()
        _set_refresh(response, tokens.refresh_token)
        return {"status": "authenticated", "tokens": tokens}
    registration_token = secrets.token_urlsafe(32)
    pending_token = secrets.token_urlsafe(32)
    identity = {"channel": challenge.channel, "destination": challenge.destination, **language_meta}
    await cache_set(_registration_key(registration_token), dumps(identity), ttl=600)
    await cache_set(_pending_identity_key(pending_token), dumps(identity), ttl=600)
    await db.commit()
    return {
        "status": "new_identity",
        "registration_token": registration_token,
        "pending_token": pending_token,
        "identity": identity,
    }


@router.post("/otp/complete-profile")
async def complete_otp_profile(payload: OtpCompleteProfileIn, request: Request, response: Response, db: DbSession):
    raw_identity = await cache_get(_registration_key(payload.registration_token))
    if not raw_identity:
        raise UnauthorizedError("Registration session expired", code="registration_expired")
    identity = loads(raw_identity, {})
    channel, destination = identity["channel"], identity["destination"]
    lookup = User.email == destination if channel == "email" else User.phone == destination
    if await db.scalar(select(User).where(lookup)):
        raise ConflictError("This identity already belongs to an account", code="identity_taken")
    user = User(
        email=destination if channel == "email" else None,
        phone=destination if channel == "phone" else None,
        is_email_verified=channel == "email",
        is_phone_verified=channel == "phone",
        first_name=payload.first_name.strip(),
        last_name=payload.last_name.strip(),
        locale=payload.locale,
        role="customer",
        auth_provider="email_otp" if channel == "email" else "phone_otp",
    )
    db.add(user)
    await db.flush()
    if channel == "email":
        await persist_authenticated_language(
            db,
            user,
            identity.get("language", "en"),
            identity.get("source", "default"),
            identity.get("country"),
        )
    tokens = await auth_service.issue_tokens(db, user, ip=request.client.host if request.client else None, user_agent=request.headers.get("user-agent"))
    await db.commit()
    await cache_delete(_registration_key(payload.registration_token))
    _set_refresh(response, tokens.refresh_token)
    return tokens


@router.post("/identities/link")
async def link_pending_identity(payload: PendingIdentityIn, user: CurrentUser, db: DbSession):
    raw_identity = await cache_get(_pending_identity_key(payload.pending_token))
    if not raw_identity:
        raise UnauthorizedError("Identity linking session expired", code="identity_link_expired")
    identity = loads(raw_identity, {})
    channel, destination = identity["channel"], identity["destination"]
    lookup = User.email == destination if channel == "email" else User.phone == destination
    owner = await db.scalar(select(User).where(lookup))
    if owner and owner.id != user.id:
        raise ConflictError("This sign-in method belongs to another account. Contact support for a reviewed recovery.", code="identity_conflict")
    if channel == "email":
        user.email, user.is_email_verified = destination, True
        await persist_authenticated_language(
            db,
            user,
            identity.get("language", "en"),
            identity.get("source", "default"),
            identity.get("country"),
        )
    else:
        user.phone, user.is_phone_verified = destination, True
    user.auth_provider = "linked"
    await db.commit()
    await cache_delete(_pending_identity_key(payload.pending_token))
    return auth_service.serialize_user(user)


@router.get("/sessions")
async def sessions(user: CurrentUser, request: Request, db: DbSession):
    rows = (await db.scalars(select(RefreshToken).where(RefreshToken.user_id == user.id).order_by(RefreshToken.created_at.desc()))).all()
    return [{
        "id": row.id,
        "user_agent": row.user_agent,
        "ip_address": row.ip_address,
        "created_at": row.created_at,
        "expires_at": row.expires_at,
        "last_activity": row.created_at,
        "is_active": row.revoked_at is None and row.expires_at.replace(tzinfo=UTC) > datetime.now(UTC),
    } for row in rows]


@router.delete("/sessions/{session_id}")
async def revoke_session(session_id: str, user: CurrentUser, db: DbSession):
    row = await db.scalar(select(RefreshToken).where(RefreshToken.id == session_id, RefreshToken.user_id == user.id))
    if not row:
        raise BadRequestError("Session not found", code="session_not_found")
    row.revoked_at = datetime.now(UTC)
    await db.commit()
    return {"code": "ok"}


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
    result = await auth_service.request_password_reset(db, str(payload.email), payload.ttl_seconds, request=request)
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
        authenticated_user = await db.scalar(select(User).where(User.email == str(profile["email"]).strip().lower()))
        if authenticated_user:
            language, source, country = await resolve_auth_language(db, authenticated_user.email, request)
            await persist_authenticated_language(db, authenticated_user, language, source, country)
            await db.commit()
        exchange_code = secrets.token_urlsafe(32)
        await google_oauth.store_exchange_payload(
            exchange_code,
            {"access_token": tokens.access_token, "refresh_token": tokens.refresh_token},
        )
        redirect = public_frontend_url("/auth/google/callback", locale, {"code": exchange_code})
        return RedirectResponse(redirect, status_code=302)
    except Exception as exc:  # noqa: BLE001 - OAuth callback must return a safe public failure for unexpected provider errors.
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
