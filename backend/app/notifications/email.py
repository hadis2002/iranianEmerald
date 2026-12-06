from __future__ import annotations

import asyncio
import logging
import smtplib
from email.message import EmailMessage
from typing import Protocol

import httpx

from app.config import settings
from app.notifications.templates import render_password_reset
from app.utils.urls import public_frontend_url

log = logging.getLogger(__name__)


class EmailDeliveryError(RuntimeError):
    """Raised when a configured provider was used and sending failed."""


class EmailProvider(Protocol):
    name: str

    def send(self, to: str, subject: str, text: str, html: str) -> None: ...


class SmtpProvider:
    name = "smtp"

    def send(self, to: str, subject: str, text: str, html: str) -> None:
        provider = settings.resolved_email_provider or "smtp"
        if provider == "smtp" and settings.looks_like_mailpit():
            log.error("Refusing to send via Mailpit while EMAIL_PROVIDER=smtp")
            raise EmailDeliveryError("SMTP is pointed at a local mail tester")
        host, port, tls, user, password = settings.smtp_connection()
        self.name = provider
        message = EmailMessage()
        message["From"] = settings.smtp_from
        message["To"] = to
        message["Subject"] = subject
        message.set_content(text)
        message.add_alternative(html, subtype="html")
        log.info("SMTP send attempted provider=%s host=%s port=%s tls=%s", provider, host, port, tls)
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
            log.error("SMTP accepted connection but refused %s recipient(s) host=%s port=%s", len(refused), host, port)
            raise EmailDeliveryError("SMTP refused the recipient")
        log.info("SMTP accepted message provider=%s host=%s port=%s", provider, host, port)


class ElasticEmailProvider:
    name = "elasticemail"

    def send(self, to: str, subject: str, text: str, html: str) -> None:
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
                detail = str(response.json().get("Error") or response.json().get("error") or "")[:240]
            except Exception:
                detail = ""
            if detail:
                log.error("Elastic Email delivery failed status=%s detail=%s", response.status_code, detail)
            else:
                log.error("Elastic Email delivery failed status=%s", response.status_code)
            raise EmailDeliveryError("Elastic Email delivery failed")
        try:
            body = response.json()
        except Exception:
            body = {}
        if not (body.get("TransactionID") or body.get("MessageID")):
            log.error("Elastic Email response missing message id status=%s", response.status_code)
            raise EmailDeliveryError("Elastic Email did not accept the message")
        log.info("Elastic Email accepted message status=%s", response.status_code)


class ResendProvider:
    name = "resend"

    def send(self, to: str, subject: str, text: str, html: str) -> None:
        log.info("Resend send attempted")
        try:
            response = httpx.post(
                "https://api.resend.com/emails",
                headers={"Authorization": f"Bearer {settings.resend_api_key}"},
                json={"from": settings.smtp_from, "to": [to], "subject": subject, "text": text, "html": html},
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
        except Exception:
            payload = {}
        if not payload.get("id"):
            log.error("Resend response had no message id status=%s", response.status_code)
            raise EmailDeliveryError("Resend did not accept the message")
        log.info("Resend accepted message status=%s", response.status_code)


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

    def send_sync(self, to: str, subject: str, text: str, html: str | None = None) -> bool:
        if not to:
            return False
        provider = self.provider()
        if provider is None:
            log.info("Email skipped (provider not ready). subject=%s", subject)
            return False
        provider.send(to, subject, text, html or _html_wrap(subject, text))
        log.info("Email sent via %s subject=%s", provider.name, subject)
        return True

    async def send(self, to: str | None, subject: str, text: str, html: str | None = None) -> bool:
        if not to:
            return False
        return await asyncio.to_thread(self.send_sync, to, subject, text, html)


email_service = EmailService()


def _html_wrap(title: str, body: str) -> str:
    safe = body.replace("\n", "<br>")
    return (
        "<!doctype html><html><body style='font-family:Tahoma,Arial,sans-serif;background:#fbfaf6;color:#2c241e;padding:24px'>"
        f"<div style='max-width:560px;margin:auto;background:#fffdf8;border:1px solid #eadfd0;border-radius:16px;padding:24px'>"
        f"<h1 style='font-size:20px;margin:0 0 12px'>{title}</h1>"
        f"<p style='line-height:1.7;margin:0'>{safe}</p>"
        f"<p style='margin-top:24px;color:#8a7666;font-size:12px'>{settings.app_name}</p>"
        "</div></body></html>"
    )


async def send_email(to: str | None, subject: str, body: str, html: str | None = None) -> bool:
    try:
        return await email_service.send(to, subject, body, html)
    except EmailDeliveryError:
        raise
    except Exception:
        log.exception("Failed to send email")
        raise EmailDeliveryError("Email delivery failed")


async def send_password_reset_email(
    to: str,
    reset_url: str,
    locale: str | None,
    user_name: str | None = None,
) -> bool:
    from_name = (settings.smtp_from.split("<")[0].strip().strip('"') if settings.smtp_from else "") or ""
    brand = from_name.strip() or (settings.elastic_email_sender_name or "").strip() or None
    subject, text, html = render_password_reset(reset_url, locale, user_name=user_name, brand_name=brand)
    return await send_email(to, subject, text, html)


async def send_order_tracking_email(order) -> None:
    to = getattr(order, "guest_email", None)
    number = getattr(order, "order_number", "")
    token = getattr(order, "tracking_token", "")
    if not to or not number or not token:
        return
    track_url = public_frontend_url("/track-order", None, {"order": number, "token": token})
    try:
        await send_email(
            to,
            f"{settings.app_name} {number}",
            (
                "Keep both values to track your order / هر دو مقدار را برای پیگیری سفارش نگه دارید.\n\n"
                f"Order number / شماره سفارش: {number}\n"
                f"Tracking token / رمز پیگیری: {token}\n\n"
                f"{track_url}\n"
            ),
        )
    except EmailDeliveryError:
        log.error("Order tracking email failed")
