const FA_DIGITS = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"]

export function toFaDigits(value: string): string {
  return value.replace(/\d/g, (d) => FA_DIGITS[Number(d)] || d)
}

function gregorianToJalali(gy: number, gm: number, gd: number): [number, number, number] {
  const g_d_n = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
  const gy2 = gm > 2 ? gy + 1 : gy
  let days =
    355666 +
    365 * gy +
    Math.floor((gy2 + 3) / 4) -
    Math.floor((gy2 + 99) / 100) +
    Math.floor((gy2 + 399) / 400) +
    gd +
    g_d_n[gm - 1]
  let jy = -1595 + 33 * Math.floor(days / 12053)
  days %= 12053
  jy += 4 * Math.floor(days / 1461)
  days %= 1461
  if (days > 365) {
    jy += Math.floor((days - 1) / 365)
    days = (days - 1) % 365
  }
  const jm = days < 186 ? 1 + Math.floor(days / 31) : 7 + Math.floor((days - 186) / 30)
  const jd = 1 + (days < 186 ? days % 31 : (days - 186) % 30)
  return [jy, jm, jd]
}

function parseStamp(value: string | Date | null | undefined): Date | null {
  if (!value) return null
  if (value instanceof Date) return Number.isNaN(value.getTime()) ? null : value
  const raw = String(value).trim()
  if (!raw) return null
  const normalized = raw.includes("T") ? raw : raw.replace(" ", "T")
  const hasZone = /[zZ]|[+-]\d{2}:?\d{2}$/.test(normalized)
  const date = new Date(hasZone ? normalized : `${normalized}Z`)
  return Number.isNaN(date.getTime()) ? null : date
}

function pad(n: number): string {
  return String(n).padStart(2, "0")
}

export function formatDateTime(value: string | Date | null | undefined, locale = "fa"): string {
  const date = parseStamp(value)
  if (!date) return ""
  const y = date.getFullYear()
  const m = date.getMonth() + 1
  const d = date.getDate()
  const hh = pad(date.getHours())
  const mm = pad(date.getMinutes())
  if (locale === "fa") {
    const [jy, jm, jd] = gregorianToJalali(y, m, d)
    return toFaDigits(`${jy}/${pad(jm)}/${pad(jd)} · ${hh}:${mm}`)
  }
  const intlLocale = locale === "ar" ? "ar" : locale === "tr" ? "tr-TR" : "en-US"
  const datePart = new Intl.DateTimeFormat(intlLocale, { month: "short", day: "numeric", year: "numeric" }).format(date)
  return `${datePart} · ${hh}:${mm}`
}

export function formatDate(value: string | Date | null | undefined, locale = "fa"): string {
  return formatDateTime(value, locale).split(" · ")[0] || ""
}
