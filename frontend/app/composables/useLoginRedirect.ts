/** Path without locale prefix, for ?redirect= query (prefix_except_default). */
export function useLoginRedirect() {
  const route = useRoute()
  const localePath = useLocalePath()
  const { locales } = useI18n()

  function pathForRedirectQuery(): string {
    let p = route.path
    for (const loc of locales.value) {
      const code = typeof loc === "string" ? loc : loc.code
      if (p === `/${code}`) return "/"
      if (p.startsWith(`/${code}/`)) return p.slice(code.length + 1) || "/"
    }
    return p
  }

  function redirectTarget(): string | null {
    const raw = String(route.query.redirect || "").trim()
    if (!raw.startsWith("/") || raw.startsWith("//")) return null
    return localePath(raw)
  }

  function afterAuthHome(role: string): string {
    const custom = redirectTarget()
    if (custom) return custom
    return localePath(role === "admin" ? "/admin" : "/")
  }

  return { redirectTarget, afterAuthHome, pathForRedirectQuery }
}
