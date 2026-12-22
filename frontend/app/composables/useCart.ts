export type CartLine = {
  product_slug: string
  packaging_code: string
  weight_g: number
  quantity: number
}

export function cartLineKey(line: Pick<CartLine, "product_slug" | "packaging_code" | "weight_g">) {
  return `${line.product_slug}:${line.packaging_code}:${line.weight_g}`
}

export function quoteLineFor(item: CartLine, quote: { items?: any[] } | null | undefined) {
  if (!quote?.items?.length) return null
  return quote.items.find(
    (q) => q.packaging_code === item.packaging_code && Number(q.weight_g) === Number(item.weight_g),
  )
}

function readPersistedCart(): CartLine[] {
  if (!import.meta.client) return []
  const raw = localStorage.getItem("damghan-cart")
  if (!raw) return []
  try {
    const parsed = JSON.parse(raw)
    if (!Array.isArray(parsed) || !parsed.length) return []
    return parsed.map((row: CartLine) => ({
      ...row,
      quantity: Math.max(1, Number(row.quantity) || 1),
    }))
  } catch {
    return []
  }
}

type CartStore = {
  revision?: number
  items: ReturnType<typeof shallowRef<CartLine[]>>
  quote: ReturnType<typeof shallowRef<any>>
  loading: ReturnType<typeof ref<boolean>>
  hydrated: ReturnType<typeof ref<boolean>>
}

const CART_STORE_KEY = "__neginSabzCartStore__"

function getCartStore(): CartStore {
  if (!import.meta.client) {
    return {
      items: shallowRef<CartLine[]>([]),
      quote: shallowRef<any>(null),
      loading: ref(false),
      hydrated: ref(false),
    }
  }
  const root = globalThis as Record<string, CartStore | undefined>
  if (!root[CART_STORE_KEY]) {
    root[CART_STORE_KEY] = {
      items: shallowRef<CartLine[]>([]),
      quote: shallowRef<any>(null),
      loading: ref(false),
      hydrated: ref(false),
    }
  }
  return root[CART_STORE_KEY]!
}

function syncCartFromStorage(store: CartStore) {
  if (!import.meta.client) return
  if (!store.items.value.length) {
    const persisted = readPersistedCart()
    if (persisted.length) store.items.value = persisted
  }
  store.hydrated.value = true
}

/** Called from the client plugin before the app mounts. */
export function initClientCart() {
  syncCartFromStorage(getCartStore())
}

export function useCart() {
  if (import.meta.server) {
    const emptyStore: CartStore = {
      items: shallowRef<CartLine[]>([]),
      quote: shallowRef<any>(null),
      loading: ref(false),
      hydrated: ref(false),
    }
    return createCartApi(emptyStore)
  }

  const store = getCartStore()
  syncCartFromStorage(store)

  return createCartApi(store)
}

function createCartApi(store: CartStore) {
  function apiRequest<T>(path: string, options: { method?: string; body?: unknown }) {
    return useApi().request<T>(path, options)
  }

  function persist() {
    if (import.meta.client) localStorage.setItem("damghan-cart", JSON.stringify(store.items.value))
  }

  function restore() {
    syncCartFromStorage(store)
  }

  function ensureHydrated() {
    if (!import.meta.client) return
    restore()
  }

  function cartLineCount() {
    return store.items.value.length
  }

  function cartUnitCount() {
    return store.items.value.reduce((sum, row) => sum + Math.max(1, Number(row.quantity) || 1), 0)
  }

  async function refresh(shipping_code?: string, country = "IR") {
    const revision = store.revision = (store.revision ?? 0) + 1
    if (!store.items.value.length) {
      store.loading.value = false
      store.quote.value = null
      return
    }
    store.loading.value = true
    try {
      const result = await apiRequest("/api/v1/cart/validate", {
        method: "POST",
        body: {
          items: store.items.value,
          shipping_code,
          country,
          channel: "retail",
        },
      })
      if (revision === store.revision) store.quote.value = result
    } catch {
      if (revision === store.revision) store.quote.value = null
    } finally {
      if (revision === store.revision) store.loading.value = false
    }
  }

  function add(line: CartLine) {
    const quantity = Math.max(1, Number(line.quantity) || 1)
    const normalized: CartLine = { ...line, quantity }
    const idx = store.items.value.findIndex(
      (item) =>
        item.product_slug === normalized.product_slug &&
        item.packaging_code === normalized.packaging_code &&
        item.weight_g === normalized.weight_g,
    )
    if (idx >= 0) {
      store.items.value = store.items.value.map((item, i) =>
        i === idx ? { ...item, quantity: item.quantity + quantity } : item,
      )
    } else {
      store.items.value = [...store.items.value, normalized]
    }
    store.hydrated.value = true
    persist()
  }

  async function addReviewed(lines:CartLine[]) {
    const snapshot=JSON.stringify(store.items.value)
    const merged=store.items.value.map(item=>({...item}))
    for(const line of lines) {
      const existing=merged.find(item=>cartLineKey(item)===cartLineKey(line))
      if(existing) existing.quantity+=line.quantity
      else merged.push({...line})
    }
    const quote=await apiRequest('/api/v1/cart/validate',{method:'POST',body:{items:merged,country:'IR',channel:'retail'}})
    if(JSON.stringify(store.items.value)!==snapshot) throw new Error('Cart changed during validation')
    store.revision=(store.revision??0)+1
    store.items.value=merged; store.quote.value=quote; store.hydrated.value=true; persist()
  }

  function updateQuantity(index: number, delta: number) {
    const row = store.items.value[index]
    if (!row) return
    const next = row.quantity + delta
    if (next < 1) return
    store.items.value = store.items.value.map((item, i) => (i === index ? { ...item, quantity: next } : item))
    persist()
  }

  function remove(index: number) {
    store.items.value = store.items.value.filter((_, i) => i !== index)
    persist()
  }

  function clear() {
    store.items.value = []
    store.quote.value = null
    store.hydrated.value = true
    if (import.meta.client) {
      localStorage.setItem("damghan-cart", "[]")
    }
  }

  /** Clear cart after checkout only if it still matches the submitted snapshot. */
  function clearAfterSuccessfulCheckout(cartSnapshot: string) {
    const current = JSON.stringify(store.items.value)
    if (store.items.value.length && current !== cartSnapshot) {
      return false
    }
    clear()
    return true
  }

  return {
    items: store.items,
    quote: store.quote,
    loading: store.loading,
    hydrated: store.hydrated,
    add,
    addReviewed,
    updateQuantity,
    remove,
    clear,
    clearAfterSuccessfulCheckout,
    refresh,
    restore,
    ensureHydrated,
    persist,
    cartLineCount,
    cartUnitCount,
  }
}
