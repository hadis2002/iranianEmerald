export function useFormatMoney() {
  const { locale } = useI18n()

  function formatMoney(amount: string | number | null | undefined, currency = "IRR") {
    const n = Number(amount)
    if (!Number.isFinite(n)) return "—"
    const loc = locale.value === "fa" ? "fa-IR" : locale.value === "ar" ? "ar-EG" : locale.value
    const grouped = new Intl.NumberFormat(loc, { maximumFractionDigits: 2 }).format(n)
    return `${grouped} ${currency === "IRR" && locale.value === "fa" ? "ریال" : currency}`
  }

  return { formatMoney }
}
