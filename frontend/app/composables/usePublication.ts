export const markets = ["retail", "retail_foreign", "wholesale", "wholesale_foreign", "export"]
export const nutrientKeys = ["energy","protein","fat","saturated","carbs","sugar","fiber","salt"]
export const labelKeys = ["producer","origin","ingredients","allergens","storage","handling","permits","contact"]
export const durationKeys = ["shelf_days","remaining_days","preparation_days"]
export const policyTitle = (key: string) => (markets.includes(key) ? "trade." : "commerce.") + key

export function usePublication() {
  const { request } = useApi()
  return useAsyncData("sales-publication", () => request<any>("/api/v1/sales/terms"), {
    dedupe:"defer", deep:false,
  })
}
