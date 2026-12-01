/** Display amounts with locale-aware grouping; IRR shown as تومان in fa. */
export function useFormatMoney() {
  const { locale } = useI18n()

  function formatMoney(amount: string | number | null | undefined, currency = "IRR") {
    const n = Number(amount)
    if (!Number.isFinite(n)) return "—"
    const loc = locale.value === "fa" ? "fa-IR" : locale.value === "ar" ? "ar-EG" : locale.value
    const grouped = new Intl.NumberFormat(loc, { maximumFractionDigits: 0 }).format(Math.round(n))
    if (currency === "IRR") {
      if (locale.value === "fa") return `${grouped} تومان`
      if (locale.value === "ar") return `${grouped} ${currency}`
      return `${grouped} IRR`
    }
    return `${grouped} ${currency}`
  }

  return { formatMoney }
}
