from functools import lru_cache
from typing import Literal

from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_LOCAL_SINKS = ("mailpit", "mailhog", "mailcatcher")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Iranian Emerald"
    app_env: Literal["development", "test", "production"] = "development"
    app_debug: bool = False
    secret_key: str = "dev-secret-change-me"
    api_prefix: str = "/api/v1"
    voice_enabled: bool = False
    ai_enabled: bool = False
    ai_runtime: Literal["ollama", "llama_cpp"] = "ollama"
    llama_cpp_url: str = "http://llama:8080"
    ai_model_api_key: str = ""
    ollama_url: str = "http://ollama:11434"
    ollama_model: str = "qwen3:1.7b"
    whisper_model: str = "tiny"
    ai_model_dir: str = "/models"
    livekit_internal_url: str = "http://livekit:7880"
    livekit_public_url: str = ""
    livekit_api_key: str = ""
    livekit_api_secret: str = ""
    frontend_url: str = Field(
        default="http://localhost:3000",
        validation_alias=AliasChoices("FRONTEND_URL", "FRONTEND_BASE_URL", "frontend_url"),
    )
    backend_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3010,http://127.0.0.1:3010,http://localhost:3012,http://127.0.0.1:3012,http://localhost:3013,http://127.0.0.1:3013,http://localhost:3014,http://127.0.0.1:3014"

    database_url: str = "sqlite+aiosqlite:///./damghan.db"
    redis_url: str = "memory://"

    jwt_secret: str = "dev-jwt-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 15
    refresh_token_days: int = 14

    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = ""

    sms_enabled: bool = False
    sms_provider: Literal["development", "smsir", "ghasedak"] = "development"
    smsir_api_key: str = ""
    smsir_template_id: int = 0
    smsir_parameter_name: str = "Code"
    smsir_line_number: int = 0
    ghasedak_api_key: str = ""
    ghasedak_template_name: str = ""
    ghasedak_line_number: str = ""

    seed_admin_email: str = "admin@damghan.com"
    seed_admin_password: str = "AdminPass123!"
    seed_customer_email: str = "customer@damghan.com"
    seed_customer_password: str = "CustomerPass123!"

    zibal_merchant: str = "zibal"
    zibal_callback_url: str = "http://localhost:8000/api/v1/payments/zibal/callback"
    zibal_mock: bool = True
    zibal_base_url: str = "https://gateway.zibal.ir"

    telegram_bot_token: str = ""
    telegram_admin_chat_id: str = ""
    telegram_enabled: bool = False

    email_enabled: bool = False
    # Local preview only: explicitly opted-in recipients use the configured real
    # provider; automated QA recipients stay in the isolated capture inbox.
    email_preview_real_recipients: str = ""
    sms_development_allowed_phones: str = ""
    email_provider: Literal["auto", "smtp", "resend", "mailpit", "elasticemail"] = "auto"
    elastic_email_api_key: str = ""
    elastic_email_sender_email: str = ""
    elastic_email_sender_name: str = ""
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "Iranian Emerald <noreply@example.com>"
    smtp_reply_to: str = ""
    smtp_allow_from_alias: bool = False
    smtp_tls: bool = True
    resend_api_key: str = ""
    admin_notify_email: str = "admin@damghan.com"
    email_default_language: Literal["en", "fa"] = "en"
    ip_geolocation_enabled: bool = True
    ip_geolocation_provider: Literal["local", "ipwhois"] = "local"
    ip_geolocation_db_path: str = "/data/geoip/dbip-country-lite.mmdb"
    ip_geolocation_external_fallback_enabled: bool = False
    ip_geolocation_auto_update: bool = True
    ip_geolocation_update_interval_hours: int = 720
    ip_geolocation_cdn_header_enabled: bool = True
    # Development/test only: the browser may report its public IP because
    # localhost/Docker hide it from the backend. Ignored in production.
    ip_geolocation_dev_client_ip_header_enabled: bool = True
    # Hard safety gate for any development override. It stays disabled unless
    # both this flag and an explicit test IP or browser-reported IP are set.
    ip_geolocation_allow_development_override: bool = False
    ip_geolocation_development_ip_override: str = ""
    ip_geolocation_url: str = "https://ipwho.is/{ip}?fields=success,country_code"
    trusted_proxy_cidrs: str = "127.0.0.1/32,::1/128"
    email_outbox_poll_seconds: float = 2.0
    email_outbox_batch_size: int = 20
    email_outbox_lease_seconds: int = 90
    email_outbox_max_attempts: int = 6
    email_outbox_retry_seconds: str = "60,300,900,3600,21600"
    email_outbox_sent_retention_days: int = 30
    email_worker_heartbeat_path: str = "/tmp/email-worker-heartbeat"
    whatsapp_number: str = ""
    sales_approved: bool = False
    seller_identity: str = ""
    food_safety_info: str = ""
    crypto_enabled: bool = False
    crypto_asset: str = ""
    crypto_network: str = ""
    crypto_address: str = ""
    crypto_confirmations: int = 0

    bank_name: str = "Bank Melli Iran"
    bank_holder: str = "Negin Sabz Iran"
    bank_card_number: str = "6037-9974-0000-0000"
    bank_sheba: str = "IR000000000000000000000000"

    rate_limit_per_minute: int = 300
    auth_rate_limit_per_minute: int = 10
    password_reset_expire_minutes: int = 120
    max_upload_mb: int = 8

    @field_validator(
        "zibal_mock",
        "app_debug",
        "email_enabled",
        "smtp_tls",
        "smtp_allow_from_alias",
        "telegram_enabled",
        "sms_enabled",
        "ip_geolocation_enabled",
        "ip_geolocation_external_fallback_enabled",
        "ip_geolocation_auto_update",
        "ip_geolocation_cdn_header_enabled",
        "ip_geolocation_dev_client_ip_header_enabled",
        "ip_geolocation_allow_development_override",
        mode="before",
    )
    @classmethod
    def parse_bool(cls, value: object) -> object:
        if isinstance(value, str):
            return value.lower() in {"1", "true", "yes", "on"}
        return value

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    @property
    def google_oauth_configured(self) -> bool:
        return bool(self.google_client_id and self.google_client_secret)

    @property
    def resolved_google_redirect_uri(self) -> str:
        if self.google_redirect_uri:
            return self.google_redirect_uri
        base = self.backend_url.rstrip("/")
        return f"{base}{self.api_prefix}/auth/google/callback"

    @property
    def use_memory_redis(self) -> bool:
        return not self.redis_url or self.redis_url.startswith("memory")

    @property
    def sms_ready(self) -> bool:
        if not self.sms_enabled:
            return False
        if self.sms_provider == "development":
            return self.app_env in {"development", "test"}
        if self.sms_provider == "smsir":
            return bool(self.smsir_api_key.strip() and self.smsir_template_id > 0)
        if self.sms_provider == "ghasedak":
            return bool(self.ghasedak_api_key.strip() and self.ghasedak_template_name.strip())
        return False

    def sms_config_errors(self) -> list[str]:
        if not self.sms_enabled:
            return ["SMS_ENABLED is false"]
        if self.sms_provider == "development":
            return ["Development SMS provider is forbidden in production"] if self.app_env == "production" else []
        if self.sms_provider == "smsir":
            return [name for ok, name in ((self.smsir_api_key.strip(), "SMSIR_API_KEY is required"), (self.smsir_template_id > 0, "SMSIR_TEMPLATE_ID is required")) if not ok]
        if self.sms_provider == "ghasedak":
            return [name for ok, name in ((self.ghasedak_api_key.strip(), "GHASEDAK_API_KEY is required"), (self.ghasedak_template_name.strip(), "GHASEDAK_TEMPLATE_NAME is required")) if not ok]
        return ["Unsupported SMS provider"]

    def looks_like_mailpit(self) -> bool:
        host = (self.smtp_host or "").lower()
        if self.smtp_port == 1025:
            return True
        return any(name in host for name in _LOCAL_SINKS)

    def smtp_from_is_local(self) -> bool:
        value = (self.smtp_from or "").lower()
        return ".local" in value or "localhost" in value

    def elastic_email_ready(self) -> bool:
        return bool(self.elastic_email_api_key.strip() and self.elastic_email_sender_email.strip())

    def transactional_from_header(self) -> str:
        if self.resolved_email_provider == "elasticemail":
            name = (self.elastic_email_sender_name or "Iranian Emerald").strip()
            email = self.elastic_email_sender_email.strip()
            return f"{name} <{email}>"
        return (self.smtp_from or "").strip()

    @property
    def password_reset_ttl_seconds(self) -> int:
        return max(60, min(int(self.password_reset_expire_minutes) * 60, 7200))

    @property
    def resolved_email_provider(self) -> str | None:
        if not self.email_enabled:
            return None
        if self.email_provider == "mailpit":
            return "mailpit"
        if self.email_provider == "elasticemail":
            return "elasticemail" if self.elastic_email_ready() else None
        if self.email_provider == "resend":
            return "resend" if self.resend_api_key else None
        if self.email_provider == "smtp":
            if not self.smtp_host or self.looks_like_mailpit():
                return None
            return "smtp"
        if self.elastic_email_ready():
            return "elasticemail"
        if self.resend_api_key:
            return "resend"
        if self.smtp_host and not self.looks_like_mailpit():
            return "smtp"
        return None

    @property
    def is_local_email_sink(self) -> bool:
        return self.resolved_email_provider == "mailpit"

    def email_config_errors(self) -> list[str]:
        if not self.email_enabled:
            return []
        errors: list[str] = []
        provider = self.email_provider
        from_addr = (self.smtp_from or "").strip()
        if provider == "mailpit":
            if self.app_env == "production":
                errors.append("EMAIL_PROVIDER=mailpit is not allowed in production")
        elif provider == "elasticemail":
            if not self.elastic_email_api_key.strip():
                errors.append("ELASTIC_EMAIL_API_KEY is required when EMAIL_PROVIDER=elasticemail")
            if not self.elastic_email_sender_email.strip():
                errors.append("ELASTIC_EMAIL_SENDER_EMAIL is required when EMAIL_PROVIDER=elasticemail")
        elif provider == "resend":
            if not self.resend_api_key:
                errors.append("RESEND_API_KEY is required when EMAIL_PROVIDER=resend")
            if not from_addr:
                errors.append("SMTP_FROM is required when EMAIL_PROVIDER=resend")
            elif self.smtp_from_is_local():
                errors.append("SMTP_FROM must be a real address for Resend, not a .local tester address")
        elif provider == "smtp":
            if not self.smtp_host:
                errors.append("SMTP_HOST is required when EMAIL_PROVIDER=smtp")
            if self.looks_like_mailpit():
                errors.append("EMAIL_PROVIDER=smtp cannot use Mailpit (port 1025 / mailpit host). Set EMAIL_PROVIDER=mailpit for local testing, or SMTP_HOST=smtp.gmail.com with an App Password")
            if not self.smtp_user:
                errors.append("SMTP_USER is required when EMAIL_PROVIDER=smtp")
            if not self.smtp_password:
                errors.append("SMTP_PASSWORD is required when EMAIL_PROVIDER=smtp (use a Gmail App Password, not the account password)")
            if not from_addr:
                errors.append("SMTP_FROM is required when EMAIL_PROVIDER=smtp")
            elif self.smtp_from_is_local():
                errors.append("SMTP_FROM must be a real address for SMTP, not a .local tester address")
            if "gmail.com" in (self.smtp_host or "").lower() and self.smtp_user and from_addr:
                from email.utils import parseaddr
                from_email = parseaddr(from_addr)[1].lower()
                if from_email != self.smtp_user.strip().lower() and not self.smtp_allow_from_alias:
                    errors.append("Gmail SMTP_FROM must match SMTP_USER unless SMTP_ALLOW_FROM_ALIAS=true for a verified Gmail alias")
        elif provider == "auto":
            if self.elastic_email_ready():
                pass
            elif self.resend_api_key:
                if not from_addr:
                    errors.append("SMTP_FROM is required for Resend")
                elif self.smtp_from_is_local():
                    errors.append("SMTP_FROM must be a real address for Resend, not a .local tester address")
            elif self.smtp_host and not self.looks_like_mailpit():
                if not self.smtp_user or not self.smtp_password:
                    errors.append("EMAIL_PROVIDER=auto SMTP mode requires SMTP_USER and SMTP_PASSWORD")
                if not from_addr:
                    errors.append("SMTP_FROM is required for SMTP")
                elif self.smtp_from_is_local():
                    errors.append("SMTP_FROM must be a real address for SMTP, not a .local tester address")
            else:
                errors.append(
                    "EMAIL_PROVIDER=auto requires Elastic Email, Resend, or real SMTP. "
                    "Use EMAIL_PROVIDER=mailpit for the local tester"
                )
        if self.app_env == "production":
            host = self.frontend_url.lower()
            if "localhost" in host or "127.0.0.1" in host:
                errors.append("FRONTEND_URL must not be localhost in production")
            if host.startswith("http://"):
                errors.append("FRONTEND_URL must use https in production so email links are not flagged as insecure")
            if self.looks_like_mailpit() or provider == "mailpit":
                errors.append("Production must use a real SMTP provider or Resend, not Mailpit")
        return errors

    @property
    def email_ready(self) -> bool:
        return self.resolved_email_provider is not None and not self.email_config_errors()

    def smtp_connection(self) -> tuple[str, int, bool, str, str]:
        if self.resolved_email_provider == "mailpit":
            return self.smtp_host or "host.docker.internal", 1025, False, "", ""
        tls = self.smtp_tls or ("gmail.com" in (self.smtp_host or "").lower() and self.smtp_port == 587)
        password = self.smtp_password
        if "gmail.com" in (self.smtp_host or "").lower():
            # Google displays app passwords in four groups for readability;
            # SMTP AUTH expects the same 16 characters without whitespace.
            password = "".join(password.split())
        return self.smtp_host, self.smtp_port, tls, self.smtp_user.strip(), password


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
