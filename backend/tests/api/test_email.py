from email.utils import parsedate_to_datetime
from unittest.mock import MagicMock

import pytest

from app.config import Settings, settings
from app.notifications.email import (
    ElasticEmailProvider,
    EmailDeliveryError,
    EmailService,
    ResendProvider,
    SmtpProvider,
)
from app.notifications.templates import render_password_reset
from app.utils.helpers import normalize_email
from app.utils.urls import public_frontend_url


def _settings(**kwargs) -> Settings:
    cfg = Settings(_env_file=None)
    defaults = {
        "email_enabled": False,
        "email_provider": "auto",
        "smtp_host": "",
        "smtp_port": 587,
        "smtp_user": "",
        "smtp_password": "",
        "smtp_from": "Negin Sabz Iran <noreply@example.com>",
        "smtp_tls": True,
        "resend_api_key": "",
        "app_env": "development",
        "frontend_url": "http://localhost:3014",
    }
    defaults.update(kwargs)
    for key, value in defaults.items():
        setattr(cfg, key, value)
    return cfg


def _enable_real_smtp(monkeypatch, host="smtp.example.com"):
    monkeypatch.setattr(settings, "email_enabled", True)
    monkeypatch.setattr(settings, "email_provider", "smtp")
    monkeypatch.setattr(settings, "smtp_host", host)
    monkeypatch.setattr(settings, "smtp_port", 587)
    monkeypatch.setattr(settings, "smtp_tls", True)
    monkeypatch.setattr(settings, "smtp_user", "sender@example.com")
    monkeypatch.setattr(settings, "smtp_password", "app-password")
    monkeypatch.setattr(settings, "smtp_from", "Negin Sabz Iran <sender@example.com>")


@pytest.mark.parametrize(
    "environment,recipient,expected_capture",
    [
        ("test", "owner@example.com", False),
        ("test", "qa@example.invalid", True),
        ("production", "customer@example.com", False),
    ],
)
def test_preview_email_only_delivers_to_opted_in_recipient(
    monkeypatch, environment, recipient, expected_capture
):
    _enable_real_smtp(monkeypatch)
    monkeypatch.setattr(settings, "app_env", environment)
    monkeypatch.setattr(
        settings, "email_preview_real_recipients", " OWNER@example.com "
    )
    deliveries = []
    monkeypatch.setattr(
        SmtpProvider,
        "send",
        lambda provider, *_args: deliveries.append(provider.capture) or "receipt",
    )
    assert EmailService().send_sync(recipient, "Code", "Synthetic test body")
    assert deliveries == [expected_capture]


def test_preview_email_respects_disabled_email(monkeypatch):
    _enable_real_smtp(monkeypatch)
    monkeypatch.setattr(settings, "email_enabled", False)
    monkeypatch.setattr(settings, "app_env", "test")
    monkeypatch.setattr(settings, "email_preview_real_recipients", "owner@example.com")
    assert not EmailService().send_sync(
        "qa@example.invalid", "Code", "Synthetic test body"
    )


def test_normalize_email_trims_and_lowercases():
    assert normalize_email("  User@Example.com ") == "user@example.com"


def test_smtp_config_requires_host():
    cfg = _settings(email_enabled=True, email_provider="smtp", smtp_host="")
    assert any("SMTP_HOST" in item for item in cfg.email_config_errors())
    assert cfg.resolved_email_provider is None
    assert not cfg.email_ready


def test_resend_config_requires_key():
    cfg = _settings(email_enabled=True, email_provider="resend", resend_api_key="")
    assert any("RESEND_API_KEY" in item for item in cfg.email_config_errors())
    assert not cfg.email_ready


def test_elasticemail_config_requires_key_and_sender():
    cfg = _settings(
        email_enabled=True,
        email_provider="elasticemail",
        elastic_email_api_key="",
        elastic_email_sender_email="",
    )
    errors = cfg.email_config_errors()
    assert any("ELASTIC_EMAIL_API_KEY" in item for item in errors)
    assert any("ELASTIC_EMAIL_SENDER_EMAIL" in item for item in errors)
    assert not cfg.email_ready
    ready = _settings(
        email_enabled=True,
        email_provider="elasticemail",
        elastic_email_api_key="ee-test-key",
        elastic_email_sender_email="sweetbaklavashop@gmail.com",
        elastic_email_sender_name="Sweet Baklava",
    )
    assert ready.resolved_email_provider == "elasticemail"
    assert ready.email_ready


def test_auto_provider_picks_resend_then_smtp():
    resend = _settings(
        email_enabled=True,
        email_provider="auto",
        resend_api_key="re_test",
        smtp_from="Negin Sabz Iran <a@example.com>",
    )
    assert resend.resolved_email_provider == "resend"
    smtp = _settings(
        email_enabled=True,
        email_provider="auto",
        smtp_host="smtp.example.com",
        smtp_user="sender@example.com",
        smtp_password="app-password",
        smtp_from="Negin Sabz Iran <sender@example.com>",
    )
    assert smtp.resolved_email_provider == "smtp"
    assert smtp.email_ready


def test_gmail_smtp_config_is_ready():
    cfg = _settings(
        email_enabled=True,
        email_provider="smtp",
        smtp_host="smtp.gmail.com",
        smtp_port=587,
        smtp_tls=True,
        smtp_user="sweetbaklavashop@gmail.com",
        smtp_password="app-password-placeholder",
        smtp_from="Sweet Baklava Shop <sweetbaklavashop@gmail.com>",
        password_reset_expire_minutes=120,
        frontend_url="http://localhost:3000",
    )
    assert cfg.resolved_email_provider == "smtp"
    assert cfg.email_ready
    host, port, tls, user, _password = cfg.smtp_connection()
    assert host == "smtp.gmail.com"
    assert port == 587
    assert tls is True
    assert user == "sweetbaklavashop@gmail.com"
    assert cfg.password_reset_ttl_seconds == 7200


def test_email_service_uses_smtp_not_elastic_when_provider_smtp(monkeypatch):
    monkeypatch.setattr(settings, "email_enabled", True)
    monkeypatch.setattr(settings, "email_provider", "smtp")
    monkeypatch.setattr(settings, "smtp_host", "smtp.gmail.com")
    monkeypatch.setattr(settings, "smtp_user", "sweetbaklavashop@gmail.com")
    monkeypatch.setattr(settings, "smtp_password", "app-password")
    monkeypatch.setattr(
        settings, "smtp_from", "Sweet Baklava Shop <sweetbaklavashop@gmail.com>"
    )
    monkeypatch.setattr(settings, "elastic_email_api_key", "ee-should-not-be-used")
    monkeypatch.setattr(
        settings, "elastic_email_sender_email", "sweetbaklavashop@gmail.com"
    )
    provider = EmailService().provider()
    assert provider is not None
    assert provider.name == "smtp"
    assert isinstance(provider, SmtpProvider)


def test_email_service_rejects_header_injection_before_provider_lookup():
    service = EmailService()
    with pytest.raises(EmailDeliveryError):
        service.send_sync(
            "victim@example.com\nBcc: attacker@example.com", "Subject", "Body"
        )
    with pytest.raises(EmailDeliveryError):
        service.send_sync(
            "victim@example.com", "Subject\r\nBcc: attacker@example.com", "Body"
        )


def test_real_provider_rejects_localhost_links(monkeypatch):
    class Provider:
        name = "smtp"

        def send(self, *_args):
            raise AssertionError("provider must not be called")

    service = EmailService()
    monkeypatch.setattr(service, "provider", lambda: Provider())
    with pytest.raises(EmailDeliveryError, match="local-only URL"):
        service.send_sync("valid@example.com", "Reset", "http://localhost:3000/reset")


def test_smtp_rejects_mailpit_and_requires_app_password():
    pointed_at_mailpit = _settings(
        email_enabled=True,
        email_provider="smtp",
        smtp_host="host.docker.internal",
        smtp_port=1025,
    )
    assert pointed_at_mailpit.resolved_email_provider is None
    assert any(
        "Mailpit" in item or "mailpit" in item.lower()
        for item in pointed_at_mailpit.email_config_errors()
    )
    missing_password = _settings(
        email_enabled=True,
        email_provider="smtp",
        smtp_host="smtp.gmail.com",
        smtp_user="a@gmail.com",
        smtp_password="",
        smtp_from="Negin Sabz Iran <a@gmail.com>",
    )
    assert not missing_password.email_ready
    mailpit = _settings(
        email_enabled=True, email_provider="mailpit", app_env="development"
    )
    assert mailpit.resolved_email_provider == "mailpit"
    assert mailpit.email_ready
    prod_mailpit = _settings(
        email_enabled=True,
        email_provider="mailpit",
        app_env="production",
        frontend_url="https://shop.example.com",
    )
    assert not prod_mailpit.email_ready


def test_production_rejects_localhost_frontend_when_email_enabled():
    cfg = _settings(
        email_enabled=True,
        email_provider="smtp",
        smtp_host="smtp.example.com",
        smtp_user="sender@example.com",
        smtp_password="app-password",
        smtp_from="Negin Sabz Iran <sender@example.com>",
        app_env="production",
        frontend_url="http://localhost:3014",
    )
    assert any("FRONTEND_URL" in item for item in cfg.email_config_errors())
    assert not cfg.email_ready


def test_reset_email_contains_frontend_url_and_locale():
    url = "https://shop.example.com/en/reset-password?token=abc123"
    subject, text, html = render_password_reset(url, "en", user_name="Leila")
    assert "Reset" in subject
    assert "Hello Leila" in text
    assert url in text
    assert url in html
    assert "2 hours" in text.lower() or "expire" in text.lower()
    fa_subject, fa_text, fa_html = render_password_reset(url, "fa", user_name="لیلا")
    assert "بازیابی" in fa_subject
    assert "سلام لیلا" in fa_text
    assert 'dir="rtl"' in fa_html
    ar_subject, _, ar_html = render_password_reset(url, "ar")
    assert "إعادة" in ar_subject
    assert 'dir="rtl"' in ar_html
    tr_subject, _, tr_html = render_password_reset(url, "tr")
    assert "sıfır" in tr_subject.lower()
    assert 'dir="ltr"' in tr_html


def test_elasticemail_provider_posts_transactional_api(monkeypatch):
    monkeypatch.setattr(settings, "email_enabled", True)
    monkeypatch.setattr(settings, "email_provider", "elasticemail")
    monkeypatch.setattr(settings, "elastic_email_api_key", "ee-test-key")
    monkeypatch.setattr(
        settings, "elastic_email_sender_email", "sweetbaklavashop@gmail.com"
    )
    monkeypatch.setattr(settings, "elastic_email_sender_name", "Sweet Baklava")
    response = MagicMock(status_code=200)
    response.json.return_value = {"TransactionID": "tx-1"}
    posted = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        posted["url"] = url
        posted["headers"] = headers
        posted["json"] = json
        return response

    monkeypatch.setattr("app.notifications.email.httpx.post", fake_post)
    ElasticEmailProvider().send("a@example.com", "Hello", "text", "<p>html</p>")
    assert posted["url"] == "https://api.elasticemail.com/v4/emails/transactional"
    assert posted["headers"]["X-ElasticEmail-ApiKey"] == "ee-test-key"
    assert posted["json"]["Recipients"]["To"] == ["a@example.com"]
    assert "sweetbaklavashop@gmail.com" in posted["json"]["Content"]["From"]
    assert posted["json"]["Content"]["Body"][0]["ContentType"] == "PlainText"


def test_elasticemail_provider_failure_raises(monkeypatch):
    monkeypatch.setattr(settings, "elastic_email_api_key", "ee-test-key")
    monkeypatch.setattr(
        settings, "elastic_email_sender_email", "sweetbaklavashop@gmail.com"
    )
    response = MagicMock(status_code=500)
    response.json.return_value = {}
    monkeypatch.setattr("app.notifications.email.httpx.post", lambda *a, **k: response)
    with pytest.raises(EmailDeliveryError):
        ElasticEmailProvider().send("a@example.com", "Hello", "text", "<p>html</p>")


def test_public_frontend_url_uses_settings(monkeypatch):
    monkeypatch.setattr(settings, "frontend_url", "https://damghan.example")
    assert (
        public_frontend_url("/reset-password", "en", {"token": "abc"})
        == "https://damghan.example/en/reset-password?token=abc"
    )
    assert (
        public_frontend_url("/reset-password", "fa", {"token": "abc"})
        == "https://damghan.example/reset-password?token=abc"
    )


def test_smtp_provider_sends_without_logging_secrets(monkeypatch):
    _enable_real_smtp(monkeypatch)
    client = MagicMock()
    smtp_cm = MagicMock()
    smtp_cm.__enter__.return_value = client
    smtp_cm.__exit__.return_value = False
    client.send_message.return_value = {}
    client.docmd.return_value = (250, b"ok")
    monkeypatch.setattr("app.notifications.email.smtplib.SMTP", lambda *a, **k: smtp_cm)
    SmtpProvider().send("a@example.com", "Hello", "text", "<p>html</p>")
    client.starttls.assert_called_once()
    client.login.assert_called_once_with("sender@example.com", "app-password")
    client.send_message.assert_called_once()


def _capture_smtp_message(monkeypatch):
    client = MagicMock()
    smtp_cm = MagicMock()
    smtp_cm.__enter__.return_value = client
    smtp_cm.__exit__.return_value = False
    client.send_message.return_value = {}
    monkeypatch.setattr("app.notifications.email.smtplib.SMTP", lambda *a, **k: smtp_cm)
    return client


def test_gmail_message_has_standard_headers_and_utf8_alternative(monkeypatch):
    _enable_real_smtp(monkeypatch, host="smtp.gmail.com")
    monkeypatch.setattr(settings, "smtp_user", "sweetbaklavashop@gmail.com")
    monkeypatch.setattr(
        settings, "smtp_from", "Iranian Emerald <sweetbaklavashop@gmail.com>"
    )
    client = _capture_smtp_message(monkeypatch)
    subject = "Iranian Emerald | وضعیت سفارش"
    SmtpProvider().send(
        "buyer@example.com",
        subject,
        "سفارش شما ثبت شد.\nTracking token: abc",
        '<!doctype html><html lang="fa" dir="rtl"><body><p>سفارش شما ثبت شد.</p></body></html>',
    )
    message = client.send_message.call_args.args[0]
    assert message.get_content_type() == "multipart/alternative"
    parts = message.get_payload()
    assert [part.get_content_type() for part in parts] == ["text/plain", "text/html"]
    assert all(part.get_content_charset() == "utf-8" for part in parts)
    assert all(part["MIME-Version"] is None for part in parts)
    assert "سفارش شما ثبت شد" in parts[0].get_content()
    assert 'dir="rtl"' in parts[1].get_content()
    assert (
        str(message["Subject"]) == subject
    )  # EmailMessage encodes the header, not the value
    assert message["Auto-Submitted"] == "auto-generated"
    assert message["X-Auto-Response-Suppress"] == "All"
    assert message["Bcc"] is None
    # Gmail assigns the Message-ID; the app must not forge an @gmail.com value.
    assert message["Message-ID"] is None


def test_non_gmail_message_id_uses_sender_domain(monkeypatch):
    _enable_real_smtp(monkeypatch, host="smtp.example.com")
    client = _capture_smtp_message(monkeypatch)
    SmtpProvider().send("a@example.com", "Hello", "text", "<p>html</p>")
    message = client.send_message.call_args.args[0]
    assert str(message["Message-ID"]).endswith("@example.com>")


def test_smtp_message_has_single_well_formed_headers_and_content_language(monkeypatch):
    _enable_real_smtp(monkeypatch)
    client = _capture_smtp_message(monkeypatch)
    SmtpProvider().send(
        "buyer@example.com",
        "Iranian Emerald | اطلاعات پیگیری سفارش",
        "سفارش شما ثبت شد.",
        '<!doctype html><html lang="fa" dir="rtl"><head><title>اطلاعات سفارش</title></head><body><p>سفارش شما ثبت شد.</p></body></html>',
    )
    message = client.send_message.call_args.args[0]
    for header in ("From", "To", "Subject", "Date", "Message-ID", "Content-Language"):
        assert len(message.get_all(header) or []) == 1, header
    assert parsedate_to_datetime(str(message["Date"])).tzinfo is not None
    # -0000 means "timezone unknown"; a numeric +0000 offset is unambiguous.
    assert str(message["Date"]).endswith("+0000")
    assert message["Content-Language"] == "fa"
    assert message["Auto-Submitted"] == "auto-generated"
    assert message["Return-Path"] is None
    parts = message.get_payload()
    assert [part.get_content_type() for part in parts] == ["text/plain", "text/html"]
    assert "سفارش شما ثبت شد" in parts[0].get_content()
    assert "<title>اطلاعات سفارش</title>" in parts[1].get_content()


def test_registry_layout_keeps_line_breaks_and_matching_footers():
    from app.notifications.registry import render_event_email

    subject, text, html = render_event_email(
        "OrderTracking",
        "en",
        {
            "order": "IR-9",
            "tracking_token": "tok-1",
            "tracking_url": "https://shop.example/track",
        },
    )
    assert subject and "IR-9" in text and "IR-9" in html
    assert "Tracking token: tok-1\nTrack your order" in text
    assert "Tracking token: tok-1<br>Track your order" in html
    assert "automated email" in text.lower() and "automated email" in html.lower()
    assert "©" in text and "©" in html

    fa_subject, fa_text, fa_html = render_event_email(
        "OrderTracking",
        "fa",
        {
            "order": "IR-9",
            "tracking_token": "tok-1",
            "tracking_url": "https://shop.example/track",
        },
    )
    assert fa_subject and "©" in fa_text and "©" in fa_html
    assert "ایمیل خودکار" in fa_text and "ایمیل خودکار" in fa_html


def test_otp_and_reset_emails_explain_why_they_were_sent():
    from app.notifications.templates import render_otp_email, render_password_reset

    _, otp_text, otp_html = render_otp_email("123456", "fa")
    assert "ایمیل امنیتی خودکار" in otp_text and "ایمیل امنیتی خودکار" in otp_html
    for locale in ("en", "fa", "ar", "tr"):
        _, reset_text, reset_html = render_password_reset(
            "https://shop.example/reset", locale
        )
        assert (
            "automated" in reset_text.lower()
            or "خودکار" in reset_text
            or "تلقائية" in reset_text
            or "otomatik" in reset_text
        )
        assert 'dir="' in reset_html


def test_resend_provider_posts_api(monkeypatch):
    monkeypatch.setattr(settings, "resend_api_key", "re_test")
    monkeypatch.setattr(settings, "smtp_from", "Negin Sabz Iran <noreply@example.com>")
    response = MagicMock(status_code=200)
    response.json.return_value = {"id": "msg_test"}
    posted = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        posted["url"] = url
        posted["headers"] = headers
        posted["json"] = json
        return response

    monkeypatch.setattr("app.notifications.email.httpx.post", fake_post)
    ResendProvider().send("a@example.com", "Hello", "text", "<p>html</p>")
    assert posted["url"] == "https://api.resend.com/emails"
    assert posted["headers"]["Authorization"] == "Bearer re_test"
    assert posted["json"]["to"] == ["a@example.com"]


def test_email_service_skips_when_disabled(monkeypatch):
    monkeypatch.setattr(settings, "email_enabled", False)
    monkeypatch.setattr(settings, "smtp_host", "")
    monkeypatch.setattr(settings, "resend_api_key", "")
    assert EmailService().provider() is None
    assert EmailService().send_sync("a@example.com", "S", "body") is False


@pytest.mark.asyncio
async def test_forgot_password_dev_fallback_when_email_disabled(client):
    response = await client.post(
        "/api/v1/auth/forgot-password", json={"email": "customer@damghan.com"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email_configured"] is False
    assert data.get("reset_token")


@pytest.mark.asyncio
async def test_forgot_password_dev_fallback_when_email_enabled_but_misconfigured(
    client, monkeypatch
):
    monkeypatch.setattr(settings, "email_enabled", True)
    monkeypatch.setattr(settings, "email_provider", "smtp")
    monkeypatch.setattr(settings, "smtp_host", "smtp.gmail.com")
    monkeypatch.setattr(settings, "smtp_port", 587)
    monkeypatch.setattr(settings, "smtp_user", "")
    monkeypatch.setattr(settings, "smtp_password", "")
    monkeypatch.setattr(settings, "app_env", "development")
    response = await client.post(
        "/api/v1/auth/forgot-password", json={"email": "customer@damghan.com"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email_configured"] is False
    assert data["email_sent"] is False
    assert data.get("reset_token")


def test_smtp_refused_recipient_is_failure(monkeypatch):
    _enable_real_smtp(monkeypatch)
    client = MagicMock()
    client.send_message.return_value = {"a@example.com": (550, b"user unknown")}
    client.docmd.return_value = (250, b"ok")
    smtp_cm = MagicMock()
    smtp_cm.__enter__.return_value = client
    smtp_cm.__exit__.return_value = False
    monkeypatch.setattr("app.notifications.email.smtplib.SMTP", lambda *a, **k: smtp_cm)
    with pytest.raises(EmailDeliveryError):
        SmtpProvider().send("a@example.com", "Hello", "text", "<p>html</p>")


def test_production_rejects_local_from_and_mailpit():
    cfg = _settings(
        email_enabled=True,
        email_provider="smtp",
        smtp_host="mailpit",
        smtp_port=1025,
        smtp_from="Negin Sabz Iran <noreply@damghan.local>",
        app_env="production",
        frontend_url="https://shop.example.com",
    )
    text = " ".join(cfg.email_config_errors())
    assert "SMTP_HOST" in text or "SMTP_FROM" in text or "mail" in text.lower()
    assert not cfg.email_ready


@pytest.mark.asyncio
async def test_forgot_password_smtp_failure_is_safe(client, monkeypatch):
    monkeypatch.setattr(settings, "email_enabled", True)
    monkeypatch.setattr(settings, "email_provider", "smtp")
    monkeypatch.setattr(settings, "smtp_host", "smtp.gmail.com")
    monkeypatch.setattr(settings, "smtp_port", 587)
    monkeypatch.setattr(settings, "smtp_tls", True)
    monkeypatch.setattr(settings, "smtp_user", "sweetbaklavashop@gmail.com")
    monkeypatch.setattr(settings, "smtp_password", "app-password")
    monkeypatch.setattr(
        settings, "smtp_from", "Sweet Baklava Shop <sweetbaklavashop@gmail.com>"
    )
    monkeypatch.setattr(settings, "app_env", "development")

    def boom(*args, **kwargs):
        raise EmailDeliveryError("SMTP delivery failed")

    monkeypatch.setattr("app.services.auth_service.send_password_reset_email", boom)
    response = await client.post(
        "/api/v1/auth/forgot-password", json={"email": "customer@damghan.com"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body.get("code") == "ok"
    assert "smtp" not in body.get("message", "").lower()
    assert "app-password" not in str(body)
    assert body.get("email_sent") is False
    assert body.get("reset_token")


@pytest.mark.asyncio
async def test_forgot_password_production_smtp_failure_is_generic(client, monkeypatch):
    monkeypatch.setattr(settings, "email_enabled", True)
    monkeypatch.setattr(settings, "email_provider", "smtp")
    monkeypatch.setattr(settings, "smtp_host", "smtp.gmail.com")
    monkeypatch.setattr(settings, "smtp_user", "sweetbaklavashop@gmail.com")
    monkeypatch.setattr(settings, "smtp_password", "app-password")
    monkeypatch.setattr(
        settings, "smtp_from", "Sweet Baklava Shop <sweetbaklavashop@gmail.com>"
    )
    monkeypatch.setattr(settings, "app_env", "production")
    monkeypatch.setattr(settings, "frontend_url", "https://shop.example.com")

    def boom(*args, **kwargs):
        raise EmailDeliveryError("SMTP delivery failed")

    monkeypatch.setattr("app.services.auth_service.send_password_reset_email", boom)
    response = await client.post(
        "/api/v1/auth/forgot-password", json={"email": "customer@damghan.com"}
    )
    assert response.status_code == 200
    body = response.json()
    assert body.get("code") == "ok"
    assert "reset_token" not in body
    assert "email_sent" not in body
    assert "If an account exists" in body.get("message", "")


@pytest.mark.asyncio
async def test_forgot_password_google_only_user_is_generic(client):
    from app.database import SessionLocal
    from app.services import auth_service

    async with SessionLocal() as db:
        await auth_service.authenticate_google_user(
            db,
            google_sub="google-only-forgot",
            email="google.only.forgot@example.com",
            first_name="G",
            last_name="O",
            locale="en",
            ip=None,
            user_agent=None,
        )
    response = await client.post(
        "/api/v1/auth/forgot-password", json={"email": "google.only.forgot@example.com"}
    )
    assert response.status_code == 200
    assert response.json().get("reset_token") is None


@pytest.mark.asyncio
async def test_health_reports_email_without_secrets(client):
    body = (await client.get("/health")).json()
    assert body["status"] == "ok"
    assert "enabled" in body["email"]
    assert "ready" in body["email"]
    assert "SMTP_PASSWORD" not in str(body)
    assert "resend_api_key" not in str(body).lower()
    assert "elastic_email_api_key" not in str(body).lower()
    assert "ee-" not in str(body)
