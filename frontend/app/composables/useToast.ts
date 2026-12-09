export type ToastKind = "ok" | "err" | "warn" | "info"

export function useToast() {
  const toast = useState<{ message: string; kind: ToastKind } | null>("app-toast", () => null)
  let timer: ReturnType<typeof setTimeout> | null = null

  function show(message: string, kind: ToastKind = "ok") {
    toast.value = { message, kind }
    if (import.meta.client) {
      if (timer) clearTimeout(timer)
      timer = setTimeout(() => {
        toast.value = null
      }, 3600)
    }
  }

  function clear() {
    toast.value = null
  }

  return { toast, show, clear }
}
