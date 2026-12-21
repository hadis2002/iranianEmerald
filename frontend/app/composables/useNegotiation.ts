export function useNegotiation() {
  const { request, upload, token } = useApi()
  const { user, loadMe } = useAuth()
  const route = useRoute()
  const { t } = useI18n()
  const config = useRuntimeConfig()
  const room = ref<any>(null)
  const messages = ref<any[]>([])
  const more = ref(false)
  const offers = ref<any[]>([])
  const moreOffers = ref(false)
  const error = ref('')
  const busy = ref(false)
  const connected = ref(false)
  const presence = ref<Record<string,boolean>>({})
  let socket: WebSocket | null = null
  let reconnect: ReturnType<typeof setTimeout> | undefined
  let fallback: ReturnType<typeof setInterval> | undefined
  let stopped = false
  let fetching = false
  let refreshQueued = false
  let attempts = 0
  let olderMessagesLoaded = false
  let olderOffersLoaded = false
  const base = computed(() => '/api/v1/negotiations/' + room.value?.id)
  const seller = computed(() => user.value?.role === 'admin')

  async function refresh() {
    if (!room.value || stopped) return
    if (fetching) { refreshQueued = true; return }
    fetching = true
    try {
      const [data, thread] = await Promise.all([
        request<any>(base.value), request<any>(base.value + '/messages'),
      ])
      room.value = data
      const known = new Map(offers.value.map(o => [o.version, o]))
      data.offers.forEach((o: any) => known.set(o.version, o))
      offers.value = [...known.values()].sort((a,b) => b.version-a.version)
      if (!olderOffersLoaded) moreOffers.value = data.more_offers
      const history = new Map(messages.value.map(m => [m.id, m]))
      thread.items.forEach((m: any) => history.set(m.id, m))
      messages.value = [...history.values()].sort((a,b) => a.sequence-b.sequence)
      if (!olderMessagesLoaded) more.value = thread.more
    } catch { error.value = t('errors.offline') }
    finally { fetching = false; if (refreshQueued) { refreshQueued = false; void refresh() } }
  }

  function connect() {
    if (stopped || !room.value || !token.value) return
    const wsBase = String(config.public.apiBase).replace(/^http/, 'ws')
    socket = new WebSocket(wsBase + '/api/v1/ws/negotiations/' + room.value.id)
    socket.onopen = () => { socket?.send(JSON.stringify({token:token.value})); attempts = 0 }
    socket.onmessage = event => {
      connected.value = true
      try { const data = JSON.parse(event.data); if(data.presence) presence.value=data.presence; if (data.revision != null && data.revision !== room.value?.revision) void refresh() } catch { /* malformed event cannot alter state */ }
    }
    socket.onclose = () => {
      connected.value = false
      if (!stopped) reconnect = setTimeout(connect, Math.min(30000, 1000 * 2 ** Math.min(attempts++, 5)))
    }
    socket.onerror = () => socket?.close()
  }

  function disconnect() {
    if (reconnect) clearTimeout(reconnect)
    if (socket) { socket.onclose = null; socket.close(); socket = null }
    connected.value = false; presence.value = {}
  }

  async function mutate(path: string, body: Record<string, unknown>, form?: FormData) {
    if (busy.value) return
    busy.value = true
    error.value = ''
    try {
      const result = form ? await upload<any>(base.value + path, form) :
        await request<any>(base.value + path, {method:'POST', body:{revision:room.value.revision, ...body}})
      await refresh()
      return result
    } catch (e: any) {
      error.value = e.code === 'conflict' ? t('errors.conflict') : t('errors.validation')
      await refresh()
      return null
    } finally { busy.value = false }
  }

  async function older(kind: 'messages' | 'offers') {
    if (busy.value) return
    busy.value = true
    try {
      if (kind === 'messages') {
        const page = await request<any>(base.value + '/messages', {query:{before:String(messages.value[0]?.sequence || 0)}})
        messages.value = [...page.items, ...messages.value]; more.value = page.more; olderMessagesLoaded = true
      } else {
        const page = await request<any>(base.value, {query:{before:String(offers.value.at(-1)?.version || 0)}})
        offers.value.push(...page.offers); moreOffers.value = page.more_offers; olderOffersLoaded = true
      }
    } catch { error.value = t('errors.offline') }
    finally { busy.value = false }
  }

  async function download(message: any) {
    try {
      const blob = await request<Blob>(base.value + '/files/' + message.id)
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a'); link.href = url; link.download = 'document.' + message.media; link.click()
      setTimeout(() => URL.revokeObjectURL(url), 1000)
    } catch { error.value = t('errors.offline') }
  }

  onMounted(async () => {
    await loadMe()
    if (!user.value) {
      await navigateTo(useLocalePath()({path:'/login',query:{redirect:route.fullPath}})); return
    }
    try {
      room.value = await request<any>(`/api/v1/negotiations/requests/${route.params.kind}/${route.params.id}`, {method:'POST'})
      await refresh(); connect()
      fallback = setInterval(() => { if (!connected.value && document.visibilityState === 'visible') void refresh() }, 10000)
    } catch { error.value = t('errors.forbidden') }
  })
  watch(token, () => { disconnect(); connect() })
  onBeforeUnmount(() => { stopped = true; disconnect(); if (fallback) clearInterval(fallback) })
  return {room, messages, offers, more, moreOffers, seller, error, busy, connected, presence, refresh, mutate, older, download}
}
