export function useLocaleAsyncData<T>(key: string, handler: (locale: string) => Promise<T>) {
  const { locale } = useI18n()
  return useAsyncData<T>(
    () => `${key}:${locale.value}`,
    () => handler(locale.value),
    {},
  )
}

export function useLocLabel() {
  const { locale } = useI18n()
  return (obj?: Record<string, string> | string | null) => {
    if (!obj) return ""
    if (typeof obj === "string") return obj
    return obj[locale.value] || obj.fa || obj.ar || obj.tr || obj.en || ""
  }
}

export function emptyI18n(): Record<string, string> {
  return { fa: "", en: "", ar: "", tr: "" }
}

export function ensureI18n(obj?: Record<string, string> | null): Record<string, string> {
  return { ...emptyI18n(), ...(obj || {}) }
}

export async function restorePreferredLocale() {
  const { locale, setLocale } = useI18n()
  const cookie = useCookie<string>("damghan-lang")
  if (cookie.value && ["fa", "en", "ar", "tr"].includes(cookie.value) && cookie.value !== locale.value) {
    await setLocale(cookie.value)
  }
}
