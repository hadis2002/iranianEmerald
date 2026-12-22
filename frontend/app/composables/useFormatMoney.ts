export function useFormatMoney() {
  const { locale, t } = useI18n()

  function formatMoney(amount: string | number | null | undefined, currency = "IRR") {
    const n = Number(amount)
    if (!Number.isFinite(n)) return "—"
    const loc = locale.value === "fa" ? "fa-IR" : locale.value === "ar" ? "ar-EG" : locale.value
    const grouped = new Intl.NumberFormat(loc, { maximumFractionDigits: 2 }).format(n)
    return `${grouped} ${currency === "IRR" && locale.value === "fa" ? "ریال" : currency}`
  }

  function formatStoreMoney(amount: string | number | null | undefined, currency = 'IRR') {
    if(currency!=='IRR')return formatMoney(amount,currency)
    if(amount==null||amount==='')return '—'
    const value=Number(amount)/10
    if(!Number.isFinite(value))return '—'
    const loc=locale.value==='fa'?'fa-IR':locale.value==='ar'?'ar-EG':locale.value
    // Presentation only. API payloads, payments, snapshots and documents stay IRR.
    return new Intl.NumberFormat(loc,{maximumFractionDigits:3}).format(value)+' '+t('storeMoney.toman')
  }
  return { formatMoney, formatStoreMoney }
}
