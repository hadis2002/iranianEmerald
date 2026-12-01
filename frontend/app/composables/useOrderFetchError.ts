import type { ApiError } from "~/composables/useApi"

/** Maps API failures to order-page copy (auth, not found, forbidden, recoverable load). */
export function useOrderFetchError() {
  const { t } = useI18n()

  function messageFor(err: unknown): string {
    const api = err as ApiError | undefined
    const code = String(api?.code || "")
    if (code === "unauthorized" || code === "401" || api?.status === 401) {
      return t("orders.sessionExpired")
    }
    if (code === "forbidden" || code === "403" || api?.status === 403) {
      return t("orders.forbidden")
    }
    if (code === "not_found" || code === "404" || api?.status === 404) {
      return t("orders.notFound")
    }
    if (code === "unavailable" || code === "offline" || api?.status === 503) {
      return t("orders.loadFailed")
    }
    if (code === "server_error" || code === "payment_error" || (api?.status && api.status >= 500)) {
      return t("orders.loadFailed")
    }
    if (api?.message && api.message !== t("errors.generic")) {
      return api.message
    }
    return t("orders.loadFailed")
  }

  function isAuthError(err: unknown): boolean {
    const api = err as ApiError | undefined
    const code = String(api?.code || "")
    return code === "unauthorized" || code === "401" || api?.status === 401
  }

  function logDev(context: string, err: unknown) {
    if (!import.meta.dev) return
    const api = err as ApiError | undefined
    console.debug(`[order:${context}]`, {
      code: api?.code,
      status: api?.status,
      backendMessage: api?.backendMessage,
    })
  }

  return { messageFor, isAuthError, logDev }
}
