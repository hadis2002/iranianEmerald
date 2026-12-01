export function useTicketSocket(ticketId: MaybeRef<string>) {
  const { token } = useApi()
  const connected = ref(false)
  const last = ref<any>(null)
  let socket: WebSocket | null = null
  let timer: number | undefined

  function url() {
    const config = useRuntimeConfig()
    const base = String(config.public.apiBase || "http://localhost:8002").replace(/^http/, "ws")
    return `${base}/api/v1/ws/tickets/${toValue(ticketId)}?token=${token.value || ""}`
  }

  function connect() {
    if (!import.meta.client || !toValue(ticketId) || !token.value) return
    try {
      socket = new WebSocket(url())
      socket.onopen = () => {
        connected.value = true
      }
      socket.onmessage = (event) => {
        try {
          last.value = JSON.parse(event.data)
        } catch {
          /* ignore */
        }
      }
      socket.onclose = () => {
        connected.value = false
        timer = window.setTimeout(connect, 2500)
      }
      socket.onerror = () => socket?.close()
    } catch {
      connected.value = false
    }
  }

  function disconnect() {
    if (timer) window.clearTimeout(timer)
    socket?.close()
    socket = null
    connected.value = false
  }

  onMounted(connect)
  onBeforeUnmount(disconnect)
  watch(() => toValue(ticketId), () => {
    disconnect()
    connect()
  })

  return { connected, last }
}
