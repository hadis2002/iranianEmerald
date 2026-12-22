export type ApiError = Error & {
  status?: number
  code?: string
  field?: string
  fields?: Record<string, string>
  details?: Record<string, any>
  /** Raw API message before i18n mapping (for auth-specific UX). */
  backendMessage?: string
}

const CODE_KEYS: Record<string, string> = {
  unauthorized: "errors.auth",
  forbidden: "errors.forbidden",
  not_found: "errors.notFound",
  validation_error: "errors.validation",
  rate_limited: "errors.rate",
  unavailable: "errors.offline",
  server_error: "errors.generic",
  bad_request: "errors.badRequest",
  conflict: "errors.conflict",
  payment_error: "errors.generic",
  email_taken: "errors.emailTaken",
  phone_taken: "errors.phoneTaken",
  invalid_weight: "errors.weightRange",
  invalid_quantity: "errors.quantityRange",
  invalid_password: "errors.currentPassword",
  invalid_reset_token: "errors.invalidResetToken",
  expired_reset_token: "errors.expiredResetToken",
  used_reset_token: "errors.usedResetToken",
  email_not_configured: "errors.emailNotConfigured",
  email_delivery_failed: "errors.emailDelivery",
  password_auth_disabled: "auth.googleIntro",
  google_auth_failed: "auth.googleFailed",
  invalid_oauth_state: "auth.googleStateInvalid",
  google_account_conflict: "auth.googleAccountConflict",
  google_link_required: "auth.googleLinkRequired",
  google_auth_not_configured: "auth.googleNotConfigured",
  google_already_linked: "auth.googleFailed",
  google_link_expired: "auth.googleStateInvalid",
  receipt_required: "checkout.receiptRequired",
}

const HTTP_STATUS_CODES: Record<number, string> = {
  401: "unauthorized",
  403: "forbidden",
  404: "not_found",
  429: "rate_limited",
  500: "server_error",
  502: "payment_error",
  503: "unavailable",
}

function normalizeErrorCode(raw: string, httpStatus?: number): string {
  if (raw && HTTP_STATUS_CODES[Number(raw)]) return HTTP_STATUS_CODES[Number(raw)]
  if (!raw && httpStatus && HTTP_STATUS_CODES[httpStatus]) return HTTP_STATUS_CODES[httpStatus]
  if (raw) return raw
  return httpStatus ? String(httpStatus) : "server_error"
}

function translate(path: string, params?: Record<string, unknown>): string {
  const app = tryUseNuxtApp()
  const t = app?.$i18n?.t as ((key: string, p?: Record<string, unknown>) => string) | undefined
  return t ? t(path, params) : path
}

function fieldLabel(field: string): string {
  const map: Record<string, string> = {
    email: "checkout.email",
    password: "auth.password",
    first_name: "checkout.firstName",
    last_name: "checkout.lastName",
    phone: "checkout.phone",
    country: "checkout.country",
    province: "checkout.province",
    city: "checkout.city",
    address_line: "checkout.exactAddress",
    line1: "checkout.line1",
    postal_code: "checkout.postal",
    receipt: "checkout.receipt",
    weight_kg: "product.weightKg",
    weight_g: "product.weight",
    quantity: "product.quantity",
    destination: "wholesale.destination",
    company: "wholesale.company",
    name: "account.fullName",
    contact_name: "account.fullName",
    current_password: "auth.currentPassword",
  }
  return map[field] ? translate(map[field]) : field
}

function sanitizeUserMessage(message: string, fallback: string) {
  if (!message) return fallback
  if (/smtp_|resend_|traceback|axioserror|internal server error|api[_-]?key|password=/i.test(message)) {
    return fallback
  }
  return message
}

export function localizeApiError(error: any): ApiError {
  const payload = error?.data || {}
  const detail = payload.detail && typeof payload.detail === "object" ? payload.detail : payload
  const httpStatus = error?.statusCode || error?.status
  const code = normalizeErrorCode(String(detail.code || payload.code || ""), httpStatus)
  const fields = (detail.details?.fields || detail.fields || {}) as Record<string, string>
  const field = String(detail.details?.field || detail.field || Object.keys(fields)[0] || "")
  const min = detail.details?.min ?? fields.min
  const max = detail.details?.max ?? fields.max
  const fallback = translate("errors.generic")
  const backendMessage = String(detail.message || payload.message || "")
  let message = ""
  if (code === "invalid_weight") {
    message = translate("errors.weightRange", { field: fieldLabel("weight_kg"), min, max })
  } else if (code === "invalid_quantity") {
    message = translate("errors.quantityRange", { field: fieldLabel("quantity"), min, max })
  } else if ((field === "password" || field === "new_password") && code === "validation_error") {
    message = translate("errors.weakPassword")
  } else if (CODE_KEYS[code]) {
    message = translate(CODE_KEYS[code])
  } else if (detail.message && !["Please check the submitted information.", "Please check the form.", "Something went wrong. Please try again."].includes(detail.message)) {
    message = field ? `${fieldLabel(field)}: ${detail.message}` : detail.message
  } else {
    message = fallback
  }
  message = sanitizeUserMessage(message, fallback)
  if (field && !message.includes(fieldLabel(field)) && code !== "invalid_weight" && code !== "invalid_quantity") {
    message = `${fieldLabel(field)}: ${message}`
  }
  const err = new Error(message) as ApiError
  err.status = error?.statusCode
  err.code = code
  err.field = field
  err.fields = fields
  err.details = detail.details || {}
  err.backendMessage = backendMessage
  return err
}

export function useApi() {
  const config = useRuntimeConfig()
  const apiBase = import.meta.server ? (config.apiBase || config.public.apiBase) : config.public.apiBase
  const token = useState<string | null>("access-token", () => null)

  async function request<T>(path: string, options: { method?: string; body?: unknown; query?: Record<string, string>; responseType?: 'json'|'blob'|'text' } = {}): Promise<T> {
    const headers: Record<string, string> = { "Content-Type": "application/json" }
    if (token.value) headers.Authorization = `Bearer ${token.value}`

    async function doFetch(): Promise<T> {
      return await $fetch<T>(`${apiBase}${path}`, {
        method: (options.method || "GET") as "GET",
        body: options.body as Record<string, unknown>,
        query: options.query,
        responseType:options.responseType,
        headers,
        credentials: "include",
      })
    }

    try {
      return await doFetch()
    } catch (error: any) {
      const status = error?.statusCode || error?.status
      if (status === 401 && import.meta.client && !path.includes("/auth/refresh")) {
        const { tryRefreshSession } = useAuth()
        const refreshed = await tryRefreshSession()
        if (refreshed) {
          if (token.value) headers.Authorization = `Bearer ${token.value}`
          try {
            return await doFetch()
          } catch (retryErr: any) {
            throw localizeApiError(retryErr)
          }
        }
      }
      throw localizeApiError(error)
    }
  }

  async function upload<T>(
    path: string,
    form: FormData | (() => FormData),
    options: { timeoutMs?: number } = {},
  ): Promise<T> {
    const buildForm = typeof form === "function" ? form : () => form
    const timeoutMs = options.timeoutMs ?? 120_000
    const headers: Record<string, string> = {}
    if (token.value) headers.Authorization = `Bearer ${token.value}`

    async function doUpload(): Promise<T> {
      return await $fetch<T>(`${apiBase}${path}`, {
        method: "POST",
        body: buildForm(),
        headers,
        credentials: "include",
        timeout: timeoutMs,
      })
    }

    try {
      return await doUpload()
    } catch (error: any) {
      const status = error?.statusCode || error?.status
      if (status === 401 && import.meta.client && !path.includes("/auth/refresh")) {
        const { tryRefreshSession } = useAuth()
        if (await tryRefreshSession()) {
          if (token.value) headers.Authorization = `Bearer ${token.value}`
          try {
            return await doUpload()
          } catch (retryErr: any) {
            throw localizeApiError(retryErr)
          }
        }
      }
      throw localizeApiError(error)
    }
  }

  return { request, upload, token }
}
