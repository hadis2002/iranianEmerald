# Email notification rules

All transactional email must use the central modules under `app/notifications`.

- Supported languages are `fa` and `en`; the complete English template is the fallback.
- Every event added to `registry.EVENTS` must contain complete `subject`, `title`, and `body` entries for both languages.
- Use `render_layout` for responsive HTML and plain-text output. Do not construct HTML or hard-code subjects in business services.
- Resolve recipient language with `notifications.language`; never derive it from the site locale, browser language, email domain, phone prefix, worker, or administrator IP.
- Manual user preference has priority. Automatic IP detection occurs only during authenticated/user-originated flows and is persisted only after successful authentication.
- Accept forwarding and country headers only from configured trusted proxies. Never store raw IP solely for email localization.
- Keep SMS providers, SMS templates, and mobile-first delivery behavior independent from this subsystem.
- Do not log OTPs, reset tokens, provider credentials, or rendered sensitive content.
- New email events require registry completeness tests, HTML/plain-text assertions, and language resolver regression tests.
- Provider acceptance is not proof of inbox delivery; report those states separately.

## Production geolocation configuration

Country lookup uses the local DB-IP Country Lite MMDB file. Runtime lookups never send user IPs to a third party. `TRUSTED_PROXY_CIDRS` must contain only actual reverse-proxy/CDN hops that overwrite forwarding headers. The resolver walks `X-Forwarded-For` from right to left and ignores headers from untrusted peers. External fallback is disabled by default. A missing, stale, or corrupt database never blocks authentication or business operations. DB-IP Lite is CC BY 4.0 and requires visible attribution; do not remove the footer credit. MMDB files must stay out of Git.

On localhost/Docker Desktop the backend normally sees a loopback or private Docker gateway, not the browser's public/VPN IP. The local MMDB cannot discover a public IP; test country switching through a real external HTTPS reverse proxy that overwrites forwarding headers, then list only that proxy's CIDR in `TRUSTED_PROXY_CIDRS`. The development override is disabled by default and requires both `IP_GEOLOCATION_ALLOW_DEVELOPMENT_OVERRIDE=true` and an explicit test IP. It is always ignored in production.

Automatic email language is recalculated from every authenticated request that has a valid trusted public IP. Manual preferences always win. When the current request has no usable country, the last successful automatic language is retained. The language is frozen when the outbox row is created and is never recalculated by the worker.

## Delivery reliability

Transactional email is recorded in PostgreSQL `email_outbox` in the same commit as the notification/business mutation. The independent `email-worker` claims batches with PostgreSQL `FOR UPDATE SKIP LOCKED`, releases the transaction before provider I/O, and finalizes only when its lease token still matches. Retry uses bounded backoff with jitter. `sent` means provider acceptance, never inbox delivery. SMTP cannot guarantee exactly-once delivery if the worker crashes after provider acceptance but before the final database update.

OTP and password reset remain direct, time-sensitive sends. Never put raw OTPs, reset tokens, passwords, credentials, or unnecessary personal data in the general outbox. New transactional events require a stable business idempotency key and complete Registry translations before merge.

## Deliverability

All messages must have a single From/To/Subject/Date, UTF-8 `multipart/alternative` with a real plain-text counterpart, `Auto-Submitted: auto-generated`, and consistent Iranian Emerald sender identity. `Date` must carry a numeric `+0000` offset; the `-0000` form means “timezone unknown” and is a needless spam signal. The HTML part carries a `<title>` and the top-level `Content-Language` header matches the rendered `lang` attribute. Do not invent a Message-ID on a domain the application does not control: Gmail submission assigns its own Message-ID, and an app-generated `@gmail.com` value is neither ours to issue nor stable across retries. Non-Gmail SMTP gets a Message-ID on the From domain. Gmail SMTP From must match `SMTP_USER` unless `SMTP_ALLOW_FROM_ALIAS=true` explicitly documents a verified alias. Return-Path is controlled by the provider and must not be forged in application headers. Provider acceptance and Mailpit rendering do not prove inbox placement. Raw Mailpit inspection confirms headers, MIME structure, charset, and text/HTML parity only; SPF/DKIM/DMARC and reputation must be verified from the received message's Gmail “Show original” output.

The worker delivers outbox rows sequentially. Parallel SMTP sessions to a shared Gmail account can trigger provider throttling and look like a compromised account; keep `EMAIL_OUTBOX_BATCH_SIZE` conservative and do not switch the worker back to `asyncio.gather` over a batch. A free `@gmail.com` mailbox is not a transactional sending domain: Gmail authentication for its own outbound mail always passes, so Spam placement is driven by account reputation, recipient engagement, link/domain mismatch, and volume. Moving to a custom sending domain with SPF, DKIM, and DMARC requires owner approval; never change the provider or From address silently.

Run `pytest tests/api/test_email_language.py tests/api/test_email_outbox.py tests/api/test_email.py tests/api/test_otp_email_template.py` for Registry, Outbox, bilingual templates, language resolution, and provider regression checks. CI must run these tests before merging changes to email events.

Real providers reject messages containing localhost/loopback URLs. Use Mailpit for ordinary development and automated tests. Real Inbox/Spam testing must be an explicit, low-volume deliverability test against an independent recipient account; SMTP acceptance is not Inbox placement evidence.
