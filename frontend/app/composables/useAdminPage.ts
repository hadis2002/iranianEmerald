export function useAdminPage<T = any>() {
  const { request } = useApi()
  const { t } = useI18n()
  const { show } = useToast()
  const state = reactive({
    rows: [] as T[],
    loading: true,
    error: "",
    q: "",
    page: 1,
    perPage: 12,
    dialogOpen: false,
    confirm: {
      open: false,
      title: "",
      body: "",
      run: null as null | (() => Promise<void>),
    },
  })

  async function load(path: string) {
    state.loading = true
    state.error = ""
    try {
      state.rows = await request<T[]>(path)
    } catch (err: any) {
      state.error = err.message || t("errors.generic")
      show(state.error, "err")
    } finally {
      state.loading = false
    }
  }

  async function run(fn: () => Promise<void>, okKey = "admin.saved") {
    try {
      await fn()
      show(t(okKey), "ok")
    } catch (err: any) {
      show(err.message || t("errors.generic"), "err")
      throw err
    }
  }

  function askConfirm(title: string, body: string, fn: () => Promise<void>) {
    state.confirm.open = true
    state.confirm.title = title
    state.confirm.body = body
    state.confirm.run = fn
  }

  function openDialog() {
    state.dialogOpen = true
  }
  function closeDialog() {
    state.dialogOpen = false
  }

  async function acceptConfirm() {
    const fn = state.confirm.run
    state.confirm.open = false
    state.confirm.run = null
    if (fn) await fn()
  }

  const filtered = computed(() => {
    const needle = state.q.trim().toLowerCase()
    if (!needle) return state.rows
    return state.rows.filter((row) => JSON.stringify(row).toLowerCase().includes(needle))
  })
  const totalPages = computed(() => Math.max(1, Math.ceil(filtered.value.length / state.perPage)))
  const paged = computed(() => {
    const start = (state.page - 1) * state.perPage
    return filtered.value.slice(start, start + state.perPage)
  })
  watch(
    () => state.q,
    () => {
      state.page = 1
    },
  )
  watch(totalPages, (n) => {
    if (state.page > n) state.page = n
  })

  return { ...toRefs(state), filtered, totalPages, paged, load, run, askConfirm, acceptConfirm, openDialog, closeDialog, show, request, state }
}
