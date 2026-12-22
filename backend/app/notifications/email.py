from __future__ import annotations

import asyncio
import logging
import re
import smtplib
from datetime import UTC, datetime
from email.message import EmailMessage
from email.utils import format_datetime, make_msgid, parseaddr
from html import escape
from typing import Protocol

import httpx

from app.config import settings
from app.notifications.templates import render_password_reset
from app.utils.urls import public_frontend_url

log = logging.getLogger(__name__)

_HTML_LANG = re.compile(
    r'<html[^>]*lang="([A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*)"', re.IGNORECASE
)


def _content_language(html: str) -> str | None:
    """Return the document language so clients and filters see the real locale."""
    match = _HTML_LANG.search(html)
    return match.group(1) if match else None


class EmailDeliveryError(RuntimeError):
    """Raised when a configured provider was used and sending failed."""


class EmailProvider(Protocol):
    name: str

    def send(self, to: str, subject: str, text: str, html: str) -> str | None: ...


class SmtpProvider:
    name = "smtp"

    def __init__(self, *, capture: bool = False):
        self.capture = capture
        if capture:
            self.name = "mailpit"

    def send(self, to: str, subject: str, text: str, html: str) -> str | None:
        provider = (
            "mailpit" if self.capture else settings.resolved_email_provider or "smtp"
        )
        if provider == "smtp" and settings.looks_like_mailpit():
            log.error("Refusing to send via Mailpit while EMAIL_PROVIDER=smtp")
            raise EmailDeliveryError("SMTP is pointed at a local mail tester")
        host, port, tls, user, password = (
            ("mailpit", 1025, False, "", "")
            if self.capture
            else settings.smtp_connection()
        )
        self.name = provider
        message = EmailMessage()
        message["From"] = settings.smtp_from
        message["To"] = to
        message["Subject"] = subject
        from_address = parseaddr(settings.smtp_from)[1]
        from_domain = (
            from_address.rsplit("@", 1)[-1].lower() if "@" in from_address else ""
        )
        # An explicit +0000 offset is a well-defined timezone. formatdate()
        # emits -0000 ("timezone unknown"), which some filters score as spam.
        message["Date"] = format_datetime(datetime.now(UTC))
        # Gmail issues its own Message-ID for submitted mail. Never invent an
        # @gmail.com Message-ID: it is not a domain this application controls,
        # and a fresh value on every retry defeats recipient duplicate folding.
        if from_domain and from_domain != "gmail.com":
            message["Message-ID"] = make_msgid(domain=from_domain)
        # RFC 3834: identify automated transactional mail so mail clients and
        # vacation responders do not treat it as a human conversation.
        message["Auto-Submitted"] = "auto-generated"
        message["X-Auto-Response-Suppress"] = "All"
        if settings.smtp_reply_to:
            if (
                any(char in settings.smtp_reply_to for char in "\r\n")
                or "@" not in parseaddr(settings.smtp_reply_to)[1]
            ):
                raise EmailDeliveryError("Invalid Reply-To header")
            message["Reply-To"] = settings.smtp_reply_to.strip()
        message.set_content(text)
        message.add_alternative(html, subtype="html")
        # MIME-Version belongs on the top-level message only; EmailMessage adds a
        # redundant copy to the HTML subpart.
        for part in message.get_payload()[1:]:
            del part["MIME-Version"]
        # set_content() clears Content-* headers, so content language must be
        # added after the body has been built.
        language = _content_language(html)
        if language:
            message["Content-Language"] = language
        log.info(
            "SMTP send attempted provider=%s host=%s port=%s tls=%s",
            provider,
            host,
            port,
            tls,
        )
        stage = "connect"
        try:
            if port == 465:
                client: smtplib.SMTP = smtplib.SMTP_SSL(host, port, timeout=20)
            else:
                client = smtplib.SMTP(host, port, timeout=20)
            with client as smtp:
                stage = "ehlo"
                smtp.ehlo()
                if tls and port != 465:
                    stage = "starttls"
                    smtp.starttls()
                    smtp.ehlo()
                if user:
                    stage = "login"
                    smtp.login(user, password)
                stage = "send"
                refused = smtp.send_message(message)
        except EmailDeliveryError:
            raise
        except Exception as exc:
            # Keep diagnostics actionable without logging credentials or SMTP text
            # that may include account identifiers.
            log.error(
                "SMTP delivery failed via host=%s port=%s stage=%s error=%s smtp_code=%s",
                host,
                port,
                stage,
                type(exc).__name__,
                getattr(exc, "smtp_code", ""),
            )
            raise EmailDeliveryError("SMTP delivery failed") from exc
        if refused:
            log.error(
                "SMTP accepted connection but refused %s recipient(s) host=%s port=%s",
                len(refused),
                host,
                port,
            )
            raise EmailDeliveryError("SMTP refused the recipient")
        log.info(
            "SMTP accepted message provider=%s host=%s port=%s", provider, host, port
        )
        return str(message["Message-ID"]) if message["Message-ID"] else None


class ElasticEmailProvider:
    name = "elasticemail"

    def send(self, to: str, subject: str, text: str, html: str) -> str:
        if not settings.elastic_email_ready():
            raise EmailDeliveryError("Elastic Email is not configured")
        from_header = settings.transactional_from_header()
        log.info("Elastic Email send attempted")
        payload = {
            "Recipients": {"To": [to]},
            "Content": {
                "From": from_header,
                "Subject": subject,
                "Body": [
                    {"ContentType": "PlainText", "Content": text, "Charset": "utf-8"},
                    {"ContentType": "HTML", "Content": html, "Charset": "utf-8"},
                ],
            },
        }
        try:
            response = httpx.post(
                "https://api.elasticemail.com/v4/emails/transactional",
                headers={
                    "X-ElasticEmail-ApiKey": settings.elastic_email_api_key.strip(),
                    "Content-Type": "application/json",
                },
                json=payload,
                timeout=20,
            )
        except Exception as exc:
            log.error("Elastic Email request failed")
            raise EmailDeliveryError("Elastic Email delivery failed") from exc
        if response.status_code >= 400:
            detail = ""
            try:
                detail = str(
                    response.json().get("Error") or response.json().get("error") or ""
                )[:240]
            except (ValueError, TypeError, AttributeError):
                detail = ""
            if detail:
                log.error(
                    "Elastic Email delivery failed status=%s detail=%s",
                    response.status_code,
                    detail,
                )
            else:
                log.error(
                    "Elastic Email delivery failed status=%s", response.status_code
                )
            raise EmailDeliveryError("Elastic Email delivery failed")
        try:
            body = response.json()
        except (ValueError, TypeError):
            body = {}
        if not (body.get("TransactionID") or body.get("MessageID")):
            log.error(
                "Elastic Email response missing message id status=%s",
                response.status_code,
            )
            raise EmailDeliveryError("Elastic Email did not accept the message")
        log.info("Elastic Email accepted message status=%s", response.status_code)
        return str(body.get("TransactionID") or body.get("MessageID"))


class ResendProvider:
    name = "resend"

    def send(self, to: str, subject: str, text: str, html: str) -> str:
        log.info("Resend send attempted")
        try:
            response = httpx.post(
                "https://api.resend.com/emails",
                headers={"Authorization": f"Bearer {settings.resend_api_key}"},
                json={
                    "from": settings.smtp_from,
                    "to": [to],
                    "subject": subject,
                    "text": text,
                    "html": html,
                },
                timeout=15,
            )
        except Exception as exc:
            log.error("Resend request failed")
            raise EmailDeliveryError("Resend delivery failed") from exc
        if response.status_code >= 400:
            log.error("Resend delivery failed status=%s", response.status_code)
            raise EmailDeliveryError("Resend delivery failed")
        try:
            payload = response.json()
        except (ValueError, TypeError):
            payload = {}
        if not payload.get("id"):
            log.error(
                "Resend response had no message id status=%s", response.status_code
            )
            raise EmailDeliveryError("Resend did not accept the message")
        log.info("Resend accepted message status=%s", response.status_code)
        return str(payload["id"])


class EmailService:
    def provider(self) -> EmailProvider | None:
        name = settings.resolved_email_provider
        if name == "elasticemail":
            return ElasticEmailProvider()
        if name == "resend":
            return ResendProvider()
        if name in {"smtp", "mailpit"}:
            return SmtpProvider()
        return None

    def send_sync_with_receipt(
        self, to: str, subject: str, text: str, html: str | None = None
    ) -> tuple[bool, str | None]:
        if not to:
            return False, None
        if any(char in subject for char in "\r\n") or any(
            char in to for char in "\r\n"
        ):
            raise EmailDeliveryError("Invalid email header")
        _, parsed_to = parseaddr(to)
        if not parsed_to or "@" not in parsed_to or parsed_to != to.strip():
            raise EmailDeliveryError("Invalid recipient address")
        provider = self.provider()
        preview_recipients = {
            value.strip().casefold()
            for value in settings.email_preview_real_recipients.split(",")
            if value.strip()
        }
        if (
            provider is not None
            and settings.app_env == "test"
            and preview_recipients
            and parsed_to.casefold() not in preview_recipients
        ):
            provider = SmtpProvider(capture=True)
        if provider is None:
            log.info("Email skipped (provider not ready). subject=%s", subject)
            return False, None
        rendered_html = html or _html_wrap(subject, text)
        if provider.name != "mailpit" and any(
            value in f"{text}\n{rendered_html}".lower()
            for value in ("localhost", "127.0.0.1", "[::1]")
        ):
            raise EmailDeliveryError("Public email contains a local-only URL")
        message_id = provider.send(to, subject, text, rendered_html)
        log.info("Email sent via %s subject=%s", provider.name, subject)
        return True, message_id

    def send_sync(
        self, to: str, subject: str, text: str, html: str | None = None
    ) -> bool:
        return self.send_sync_with_receipt(to, subject, text, html)[0]

    async def send(
        self, to: str | None, subject: str, text: str, html: str | None = None
    ) -> bool:
        if not to:
            return False
        return await asyncio.to_thread(self.send_sync, to, subject, text, html)

    async def send_with_receipt(
        self, to: str, subject: str, text: str, html: str | None = None
    ) -> tuple[bool, str | None]:
        return await asyncio.to_thread(
            self.send_sync_with_receipt, to, subject, text, html
        )


email_service = EmailService()


def _html_wrap(title: str, body: str) -> str:
    safe = escape(body).replace("\n", "<br>")
    return (
        "<!doctype html><html><body style='font-family:Tahoma,Arial,sans-serif;background:#fbfaf6;color:#2c241e;padding:24px'>"
        f"<div style='max-width:560px;margin:auto;background:#fffdf8;border:1px solid #eadfd0;border-radius:16px;padding:24px'>"
        f"<h1 style='font-size:20px;margin:0 0 12px'>{escape(title)}</h1>"
        f"<p style='line-height:1.7;margin:0'>{safe}</p>"
        f"<p style='margin-top:24px;color:#8a7666;font-size:12px'>{settings.app_name}</p>"
        "</div></body></html>"
    )


async def send_email(
    to: str | None, subject: str, body: str, html: str | None = None
) -> bool:
    try:
        return await email_service.send(to, subject, body, html)
    except EmailDeliveryError:
        raise
    except Exception:
        log.exception("Failed to send email")
        raise EmailDeliveryError("Email delivery failed") from None


async def send_password_reset_email(
    to: str,
    reset_url: str,
    locale: str | None,
    user_name: str | None = None,
) -> bool:
    from_name = (
        settings.smtp_from.split("<")[0].strip().strip('"')
        if settings.smtp_from
        else ""
    ) or ""
    brand = (
        from_name.strip() or (settings.elastic_email_sender_name or "").strip() or None
    )
    subject, text, html = render_password_reset(
        reset_url, locale, user_name=user_name, brand_name=brand
    )
    return await send_email(to, subject, text, html)


async def send_order_tracking_email(order, db=None, *, commit=True) -> None:
    to = getattr(order, "guest_email", None)
    number = getattr(order, "order_number", "")
    token = getattr(order, "tracking_token", "")
    if not to or not number or not token:
        return
    track_url = public_frontend_url(
        "/track-order", None, {"order": number, "token": token}
    )
    if db is None:
        log.error("Order tracking requires a database session for durable delivery")
        return
    from app.models import User
    from app.notifications.language import resolve_user_language
    from app.notifications.outbox import enqueue

    user = (
        await db.get(User, order.user_id) if getattr(order, "user_id", None) else None
    )
    language = await resolve_user_language(db, user)
    await enqueue(
        db,
        event="OrderTracking",
        recipient=to,
        user_id=getattr(order, "user_id", None),
        language=language,
        data={"order": number, "tracking_token": token, "tracking_url": track_url},
        idempotency_key=f"order-tracking:{getattr(order, 'id', number)}:{token}",
        priority=50,
    )
    if commit:
        await db.commit()
