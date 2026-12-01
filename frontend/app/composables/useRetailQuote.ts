/** Retail baklava: 1,800,000 Toman per 1000g → 1800 Toman per gram (per package, excl. packaging). */
export const RETAIL_TOMAN_PER_GRAM = 1800
export const RETAIL_MIN_WEIGHT_G = 1
export const RETAIL_MAX_WEIGHT_G = 2000

export type QuoteLineLike = {
  weight_g?: number | string
  quantity?: number | string
  unit_price_per_kg?: number | string
  packaging_extra?: number | string
  line_total?: number | string
}

export function parseRetailWeightGrams(raw: string): number | null {
  const text = raw.trim()
  if (!text || !/^\d+$/.test(text)) return null
  const n = Number(text)
  if (!Number.isSafeInteger(n) || n < RETAIL_MIN_WEIGHT_G || n > RETAIL_MAX_WEIGHT_G) return null
  return n
}

export function isValidRetailWeightGrams(weightG: number): boolean {
  return Number.isInteger(weightG) && weightG >= RETAIL_MIN_WEIGHT_G && weightG <= RETAIL_MAX_WEIGHT_G
}

/** Per-package and line totals from a server quote line (authoritative for checkout). */
export function retailLineBreakdown(line: QuoteLineLike | null | undefined) {
  if (!line) return null
  const weightG = Number(line.weight_g)
  const packQty = Math.max(1, Number(line.quantity) || 1)
  const perKg = Number(line.unit_price_per_kg)
  const packagingPerPack = Number(line.packaging_extra) || 0
  if (!Number.isFinite(weightG) || !Number.isFinite(perKg)) return null
  const baklavaPerPack = (perKg * weightG) / 1000
  const perPackSubtotal = baklavaPerPack + packagingPerPack
  const lineTotal = Number(line.line_total)
  return {
    weightG,
    packQty,
    totalBaklavaWeightG: weightG * packQty,
    baklavaPerPack,
    packagingPerPack,
    perPackSubtotal,
    lineTotal: Number.isFinite(lineTotal) ? lineTotal : perPackSubtotal * packQty,
  }
}
