const SESSION_KEY = "last-order"
const STORE_KEY = "damghan-last-order"

export type TrackingCreds = { number: string; token: string }

export function useTracking() {
  function save(number: string, token: string) {
    if (!import.meta.client || !number || !token) return
    const payload = JSON.stringify({ number, token, savedAt: Date.now() })
    sessionStorage.setItem(SESSION_KEY, payload)
    localStorage.setItem(STORE_KEY, payload)
  }

  function load(): TrackingCreds | null {
    if (!import.meta.client) return null
    for (const key of [SESSION_KEY, STORE_KEY]) {
      try {
        const raw = (key === SESSION_KEY ? sessionStorage : localStorage).getItem(key)
        if (!raw) continue
        const data = JSON.parse(raw)
        if (data?.number && data?.token) return { number: String(data.number), token: String(data.token) }
      } catch {
        /* ignore broken storage */
      }
    }
    return null
  }

  async function copy(value: string) {
    if (!import.meta.client) return
    await navigator.clipboard.writeText(value)
  }

  return { save, load, copy }
}
