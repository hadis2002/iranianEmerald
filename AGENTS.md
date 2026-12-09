# Repository development rules

## Transactional email

- Register every transactional event in `app.notifications.registry` with complete Persian and English copy.
- Enqueue business email through the PostgreSQL transactional outbox; do not call providers from business services.
- Define a stable business idempotency key and preserve the resolved email language in the outbox row.
- Use the shared HTML/plain-text layout. Do not store OTPs, reset tokens, passwords, credentials, or unnecessary PII in outbox payloads or logs.
- Runtime country lookup must use the local DB-IP Country Lite database. Never add an external lookup fallback without explicit approval and privacy review.
- Manual email language always wins. Interface locale never controls email language.
- Add Registry, language, Outbox, retry, and security tests for every new event.

## User feedback UI

- Use `useAlert()` for dialogs and confirmations and its toast method (or the shared `useToast()` primitive) for non-blocking feedback.
- Do not use native `alert`, `confirm`, or `prompt`, and do not import SweetAlert2 directly in pages/components.
- Use existing CSS variables and design tokens; support light/dark mode, RTL/LTR, keyboard focus, reduced motion, responsive layouts, and WCAG-friendly contrast.
- All user-facing feedback must use central i18n keys for fa/en/ar/tr. Never render raw technical backend errors or unsanitized HTML.
- Keep form field validation inline. Reserve blocking dialogs for important or destructive decisions.
