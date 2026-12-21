import logging
import secrets
from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.exceptions import (
    BadRequestError,
    ConflictError,
    NotFoundError,
    ServiceUnavailableError,
    UnauthorizedError,
)
from app.models import PasswordReset, RefreshToken, User, UserRole
from app.notifications.email import EmailDeliveryError, send_password_reset_email
from app.notifications.language import resolve_user_language
from app.schemas.common import LoginIn, RegisterIn, TokenOut, UserOut
from app.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)
from app.services.notify import emit
from app.utils.cache import enforce_rate_limit
from app.utils.helpers import normalize_email, sha256
from app.utils.urls import email_is_configured, public_frontend_url

log = logging.getLogger(__name__)


def serialize_user(user: User) -> UserOut:
    base = UserOut.model_validate(user)
    return base.model_copy(
        update={
            "has_password": bool(user.password_hash),
            "has_google": bool(user.google_sub),
        }
    )


def _sync_auth_provider(user: User) -> None:
    has_pw = bool(user.password_hash)
    has_google = bool(user.google_sub)
    if has_pw and has_google:
        user.auth_provider = "linked"
    elif has_google:
        user.auth_provider = "google"
    else:
        user.auth_provider = "password"


async def register_user(db: AsyncSession, payload: RegisterIn, ip: str) -> TokenOut:
    await enforce_rate_limit(f"auth:register:{ip}", settings.auth_rate_limit_per_minute)
    email = normalize_email(str(payload.email))
    existing = await db.scalar(select(User).where(User.email == email))
    if existing:
        raise ConflictError("An account with this email already exists", code="email_taken", details={"field": "email"})
    if payload.phone:
        taken_phone = await db.scalar(select(User).where(User.phone == payload.phone))
        if taken_phone:
            raise ConflictError("An account with this phone already exists", code="phone_taken", details={"field": "phone"})
    user = User(
        email=email,
        password_hash=hash_password(payload.password),
        first_name=payload.first_name.strip(),
        last_name=payload.last_name.strip(),
        phone=payload.phone,
        locale=payload.locale,
        role=UserRole.CUSTOMER.value,
        auth_provider="password",
    )
    db.add(user)
    await db.flush()
    tokens = await issue_tokens(db, user)
    await emit(
        db,
        "UserRegistered",
        user_id=user.id,
        user_email=user.email,
        title="Welcome to Iranian Emerald",
        body="Your account is ready.",
        notify_admins=True,
        data={"email": user.email},
    )
    return tokens


async def login_user(db: AsyncSession, payload: LoginIn, ip: str, user_agent: str | None) -> TokenOut:
    await enforce_rate_limit(f"auth:login:{ip}", settings.auth_rate_limit_per_minute)
    user = await db.scalar(select(User).where(User.email == normalize_email(str(payload.email))))
    if not user or not user.password_hash:
        raise UnauthorizedError("Invalid email or password")
    if not verify_password(payload.password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")
    if not user.is_active:
        raise UnauthorizedError("This account is disabled")
    tokens = await issue_tokens(db, user, ip=ip, user_agent=user_agent)
    await db.commit()
    return tokens


async def issue_tokens(db: AsyncSession, user: User, ip: str | None = None, user_agent: str | None = None) -> TokenOut:
    access = create_access_token(user.id, user.role)
    refresh, jti, expires = create_refresh_token(user.id, user.role)
    db.add(
        RefreshToken(
            user_id=user.id,
            jti=jti,
            token_hash=sha256(refresh),
            expires_at=expires,
            ip_address=ip,
            user_agent=user_agent,
        )
    )
    return TokenOut(
        access_token=access,
        refresh_token=refresh,
        expires_in=settings.access_token_minutes * 60,
        user=serialize_user(user),
    )


async def rotate_refresh(db: AsyncSession, refresh_token: str, ip: str | None = None) -> TokenOut:
    from app.security import decode_token

    try:
        payload = decode_token(refresh_token)
    except ValueError as exc:
        raise UnauthorizedError("Invalid or expired refresh token") from exc
    if payload.get("type") != "refresh":
        raise UnauthorizedError("Invalid token type")
    stored = await db.scalar(select(RefreshToken).where(RefreshToken.jti == payload.get("jti")))
    if not stored or stored.token_hash != sha256(refresh_token):
        raise UnauthorizedError("Refresh token is not recognized")
    if stored.revoked_at is not None:
        stored.revoked_at = stored.revoked_at
        raise UnauthorizedError("Refresh token has been revoked")
    if stored.expires_at.replace(tzinfo=UTC) < datetime.now(UTC):
        raise UnauthorizedError("Refresh token expired")
    user = await db.scalar(select(User).where(User.id == stored.user_id, User.is_active.is_(True)))
    if not user:
        raise UnauthorizedError("Account is not available")
    stored.revoked_at = datetime.now(UTC)
    tokens = await issue_tokens(db, user, ip=ip)
    stored.replaced_by_id = None
    await db.commit()
    return tokens


async def revoke_refresh(db: AsyncSession, refresh_token: str | None) -> None:
    if not refresh_token:
        return
    from app.security import decode_token

    try:
        payload = decode_token(refresh_token)
    except ValueError:
        return
    stored = await db.scalar(select(RefreshToken).where(RefreshToken.jti == payload.get("jti")))
    if stored and stored.revoked_at is None:
        stored.revoked_at = datetime.now(UTC)
        await db.commit()


async def link_google_to_user(
    db: AsyncSession,
    user: User,
    *,
    google_sub: str,
    email: str,
    ip: str | None,
    user_agent: str | None,
) -> TokenOut:
    email = normalize_email(email)
    if email != user.email:
        raise ConflictError("Google account email does not match your profile email", code="google_email_mismatch")
    taken = await db.scalar(select(User).where(User.google_sub == google_sub, User.id != user.id))
    if taken:
        raise ConflictError("This Google account is already linked to another user", code="google_account_conflict")
    if user.google_sub and user.google_sub != google_sub:
        raise ConflictError("Your account is linked to a different Google account", code="google_account_conflict")
    user.google_sub = google_sub
    user.is_email_verified = True
    _sync_auth_provider(user)
    tokens = await issue_tokens(db, user, ip=ip, user_agent=user_agent)
    await db.commit()
    return tokens


async def authenticate_google_user(
    db: AsyncSession,
    *,
    google_sub: str,
    email: str,
    first_name: str,
    last_name: str,
    locale: str,
    ip: str | None,
    user_agent: str | None,
) -> TokenOut:
    email = normalize_email(email)
    by_sub = await db.scalar(select(User).where(User.google_sub == google_sub))
    if by_sub:
        if not by_sub.is_active:
            raise UnauthorizedError("This account is disabled")
        tokens = await issue_tokens(db, by_sub, ip=ip, user_agent=user_agent)
        await db.commit()
        return tokens

    by_email = await db.scalar(select(User).where(User.email == email))
    if by_email:
        if by_email.google_sub and by_email.google_sub != google_sub:
            raise ConflictError(
                "This email is linked to a different Google account",
                code="google_account_conflict",
            )
        if not by_email.is_active:
            raise UnauthorizedError("This account is disabled")
        if by_email.password_hash and not by_email.google_sub:
            raise ConflictError(
                "An account with this email already exists. Sign in with your password, then connect Google from your account settings.",
                code="google_link_required",
            )
        by_email.google_sub = google_sub
        by_email.is_email_verified = True
        if not by_email.first_name and first_name:
            by_email.first_name = first_name
        if not by_email.last_name and last_name:
            by_email.last_name = last_name
        _sync_auth_provider(by_email)
        tokens = await issue_tokens(db, by_email, ip=ip, user_agent=user_agent)
        await db.commit()
        return tokens

    user = User(
        email=email,
        password_hash=None,
        google_sub=google_sub,
        auth_provider="google",
        first_name=first_name.strip() or email.split("@", 1)[0],
        last_name=last_name.strip(),
        locale=locale or "fa",
        role=UserRole.CUSTOMER.value,
        is_email_verified=True,
    )
    db.add(user)
    await db.flush()
    tokens = await issue_tokens(db, user, ip=ip, user_agent=user_agent)
    await emit(
        db,
        "UserRegistered",
        user_id=user.id,
        user_email=user.email,
        title="Welcome to Iranian Emerald",
        body="Your account is ready.",
        notify_admins=True,
        data={"email": user.email, "provider": "google"},
    )
    return tokens


async def request_password_reset(db: AsyncSession, email: str, ttl_seconds: int | None = None, request=None) -> dict[str, object]:
    configured = email_is_configured()
    email = normalize_email(email)
    log.info("Forgot password requested provider=%s", settings.resolved_email_provider)
    if settings.email_enabled and not configured:
        if settings.app_env == "production":
            log.error("Password reset blocked: EMAIL_ENABLED=true but the email provider is not ready")
        else:
            log.warning(
                "EMAIL_ENABLED=true but the email provider is not ready; skipping send in development (reset_token available when applicable)"
            )
    if settings.app_env == "production" and not configured:
        log.error("Password reset blocked: email is not configured in production")
        raise ServiceUnavailableError(
            "Unable to send a reset email right now. Please try again later.",
            code="email_not_configured",
        )

    user = await db.scalar(select(User).where(User.email == email))
    delivery = "disabled"
    if configured:
        delivery = settings.resolved_email_provider or "smtp"
    result: dict[str, object] = {
        "token": None,
        "email_configured": configured,
        "email_sent": False,
        "provider_accepted": False,
        "delivery": delivery,
    }
    if not user or not user.is_active:
        log.info("Forgot password: no active account matched")
        return result
    if not user.password_hash:
        log.info("Forgot password: account matched user_id=%s but has no password", user.id)
        return result

    log.info("Forgot password: active account matched user_id=%s", user.id)
    now = datetime.now(UTC)
    previous = (await db.scalars(select(PasswordReset).where(PasswordReset.user_id == user.id, PasswordReset.used_at.is_(None)))).all()
    for item in previous:
        item.used_at = now

    ttl = settings.password_reset_ttl_seconds
    if settings.app_env != "production" and ttl_seconds is not None:
        ttl = max(0, min(int(ttl_seconds), settings.password_reset_ttl_seconds))

    token = secrets.token_hex(32)
    db.add(
        PasswordReset(
            user_id=user.id,
            token_hash=sha256(token),
            expires_at=now + timedelta(seconds=ttl),
        )
    )
    await db.commit()
    log.info("Password reset token created for user_id=%s", user.id)

    if request is not None:
        from app.notifications.language import resolve_auth_language
        email_language, _, _ = await resolve_auth_language(db, user.email, request)
    else:
        email_language = await resolve_user_language(db, user)
    reset_url = public_frontend_url("/reset-password", email_language, {"token": token})
    if configured:
        log.info("Password reset email sending via provider=%s delivery=%s", settings.resolved_email_provider, delivery)
        try:
            display_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
            sent = await send_password_reset_email(user.email, reset_url, email_language, user_name=display_name or None)
        except EmailDeliveryError:
            log.error("Password reset email delivery failed for user_id=%s", user.id)
            sent = False
        result["email_sent"] = sent
        result["provider_accepted"] = sent
        if sent:
            log.info("Password reset email accepted by provider=%s user_id=%s", settings.resolved_email_provider, user.id)
        else:
            log.warning("Password reset token created but email was not delivered user_id=%s", user.id)
    result["token"] = token
    return result


async def change_password(db: AsyncSession, user: User, current: str | None, new_password: str) -> None:
    if user.password_hash and (not current or not verify_password(current, user.password_hash)):
        raise BadRequestError("Current password is incorrect", code="invalid_password", details={"field": "current_password"})
    user.password_hash = hash_password(new_password)
    _sync_auth_provider(user)
    tokens = (await db.scalars(select(RefreshToken).where(RefreshToken.user_id == user.id, RefreshToken.revoked_at.is_(None)))).all()
    now = datetime.now(UTC)
    for item in tokens:
        item.revoked_at = now
    await db.commit()


async def reset_password(db: AsyncSession, token: str, password: str) -> None:
    if not token or not token.strip():
        raise BadRequestError("Reset token is missing", code="invalid_reset_token")
    record = await db.scalar(select(PasswordReset).where(PasswordReset.token_hash == sha256(token.strip())))
    if not record:
        raise BadRequestError("This reset link is invalid", code="invalid_reset_token")
    if record.used_at is not None:
        raise BadRequestError("This reset link has already been used", code="used_reset_token")
    if record.expires_at.replace(tzinfo=UTC) <= datetime.now(UTC):
        raise BadRequestError("This reset link has expired", code="expired_reset_token")
    user = await db.scalar(select(User).where(User.id == record.user_id))
    if not user or not user.is_active:
        raise NotFoundError("User not found")
    user.password_hash = hash_password(password)
    _sync_auth_provider(user)
    now = datetime.now(UTC)
    record.used_at = now
    tokens = (await db.scalars(select(RefreshToken).where(RefreshToken.user_id == user.id, RefreshToken.revoked_at.is_(None)))).all()
    for item in tokens:
        item.revoked_at = now
    await db.commit()
    log.info("Password reset completed for user_id=%s", user.id)
