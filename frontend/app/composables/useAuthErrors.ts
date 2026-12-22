import type { ApiError } from "./useApi"

export type AuthScene = "login" | "register" | "forgot" | "reset" | "google"

const GOOGLE_CODE_KEYS: Record<string, string> = {
  google_auth_failed: "auth.googleFailed",
  google_auth_not_configured: "auth.googleNotConfigured",
  google_already_linked: "auth.googleFailed",
  invalid_oauth_state: "auth.googleStateInvalid",
  google_link_expired: "auth.googleStateInvalid",
  google_account_conflict: "auth.googleAccountConflict",
  google_email_mismatch: "auth.googleAccountConflict",
  google_link_required: "auth.googleLinkRequired",
  password_auth_disabled: "auth.googleLinkRequired",
}

function backendLower(err: ApiError): string {
  return String(err.backendMessage || "").toLowerCase()
}

function looksTechnical(message: string): boolean {
  return /smtp_|resend_|traceback|axioserror|internal server error|api[_-]?key|password=/i.test(message)
}

export function useAuthErrors() {
  const { t } = useI18n()

  function authError(error: unknown, scene: AuthScene): string {
    if (import.meta.client && typeof navigator !== "undefined" && !navigator.onLine) {
      return t("auth.errors.network")
    }

    const err = error as ApiError
    const code = String(err?.code || "")
    const status = Number(err?.status || 0)

    if (scene === "google" || GOOGLE_CODE_KEYS[code]) {
      const key = GOOGLE_CODE_KEYS[code]
      if (key) return t(key)
      return t("auth.googleFailed")
    }

    if (code === "rate_limited") {
      const seconds = Number(err?.details?.retry_after || 0)
      if (seconds > 0) {
        return localeRateLimit(seconds)
      }
      return t("auth.errors.tooManyAttempts")
    }

    if(code==='email_delivery_unavailable') return t('authDelivery.emailUnavailable')
    if(code==='sms_delivery_unavailable') return t('authDelivery.smsUnavailable')
    if (code === "invalid_reset_token") return t("auth.errors.resetLinkInvalid")
    if (code === "expired_reset_token") return t("auth.errors.resetLinkExpired")
    if (code === "used_reset_token") return t("auth.errors.resetLinkUsed")

    if (scene === "login" && code === "unauthorized") {
      const back = backendLower(err)
      if (/disabled/.test(back)) return t("auth.errors.accountDisabled")
      if (/invalid email or password/.test(back)) return t("auth.errors.invalidCredentials")
      if (/expired|invalid.*token|revoked|not recognized/.test(back)) return t("auth.errors.sessionExpired")
      return t("auth.errors.invalidCredentials")
    }

    if (scene === "register") {
      if (code === "email_taken") return t("auth.errors.emailRegistered")
      if (code === "phone_taken") return t("auth.errors.phoneRegistered")
      if (code === "validation_error") {
        const field = err.field || Object.keys(err.fields || {})[0] || ""
        if (field === "password") return t("errors.weakPassword")
        if (field === "email") return t("auth.errors.invalidEmail")
        return t("auth.errors.checkForm")
      }
    }

    if (scene === "forgot") {
      if (code === "validation_error") return t("auth.errors.invalidEmail")
      if (code === "email_delivery_failed") return t("auth.errors.emailSendFailed")
      if (code === "email_not_configured") return t("auth.errors.emailUnavailable")
      if (code === "unavailable" || status >= 500 || code === "server_error") return t("auth.errors.server")
    }

    if (scene === "reset") {
      if (code === "validation_error") {
        const field = err.field || ""
        if (field === "password" || field === "new_password") return t("errors.weakPassword")
        return t("auth.errors.checkForm")
      }
    }

    if (status >= 500 || code === "server_error" || code === "unavailable") {
      return t("auth.errors.server")
    }

    const msg = String(err?.message || "")
    if (looksTechnical(msg)) return t("auth.errors.generic")

    const unhelpful = new Set([
      t("errors.auth"),
      t("errors.generic"),
      t("errors.validation"),
      t("errors.badRequest"),
      t("errors.conflict"),
    ])

    if (code === "email_taken") return t("auth.errors.emailRegistered")
    if (code === "phone_taken") return t("auth.errors.phoneRegistered")

    if (unhelpful.has(msg)) {
      if (scene === "login" && code === "unauthorized") return t("auth.errors.invalidCredentials")
      if (scene === "register" && code === "validation_error") return t("auth.errors.checkForm")
      return t("auth.errors.generic")
    }

    return msg || t("auth.errors.generic")
  }

  return { authError }
}

function localeRateLimit(seconds: number): string {
  const locale = String(tryUseNuxtApp()?.$i18n?.locale?.value || "fa")
  if (locale.startsWith("fa")) return `امکان ارسال مجدد تا ${seconds} ثانیه دیگر فعال می‌شود.`
  return `Please wait ${seconds} seconds before trying again.`
}
