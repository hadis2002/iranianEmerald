export type AlertKind = "success" | "error" | "warning" | "info"

export function useAlert() {
  const { t, locale, locales } = useI18n()
  const toastService = useToast()
  const direction = computed(() => ((locales.value as any[]).find(item => item.code === locale.value)?.dir || "ltr"))

  const safeMessage = (value?: string) => {
    if (!value) return t("alerts.genericError")
    return String(value).replace(/\s+/g, " ").slice(0, 500)
  }

  async function fire(kind: AlertKind, message: string, title?: string) {
    if (!import.meta.client) return
    const Swal = (await import("sweetalert2")).default
    return Swal.fire({
      icon: kind,
      title: title || t(`alerts.${kind}`),
      text: safeMessage(message),
      confirmButtonText: t("alerts.confirm"),
      customClass: { popup: "ie-alert", confirmButton: "ie-alert__primary", title: "ie-alert__title" },
      buttonsStyling: false,
      heightAuto: false,
      returnFocus: true,
      allowOutsideClick: kind !== "error",
      didOpen: popup => popup.setAttribute("dir", direction.value),
    })
  }

  async function confirm(message: string, options: { title?: string; destructive?: boolean; confirmText?: string; cancelText?: string } = {}) {
    if (!import.meta.client) return false
    const Swal = (await import("sweetalert2")).default
    const result = await Swal.fire({
      icon: options.destructive ? "warning" : "question",
      title: options.title || t("alerts.confirmTitle"),
      text: safeMessage(message),
      showCancelButton: true,
      reverseButtons: direction.value === "rtl",
      confirmButtonText: options.confirmText || t("alerts.confirm"),
      cancelButtonText: options.cancelText || t("alerts.cancel"),
      customClass: {
        popup: "ie-alert", title: "ie-alert__title",
        confirmButton: options.destructive ? "ie-alert__danger" : "ie-alert__primary",
        cancelButton: "ie-alert__secondary",
        actions: "ie-alert__actions",
      },
      buttonsStyling: false,
      heightAuto: false,
      returnFocus: true,
      focusCancel: options.destructive,
      didOpen: popup => popup.setAttribute("dir", direction.value),
    })
    return result.isConfirmed
  }

  async function loading(message?: string) {
    if (!import.meta.client) return
    const Swal = (await import("sweetalert2")).default
    return Swal.fire({
      title: message || t("alerts.loading"), allowOutsideClick: false, allowEscapeKey: false,
      showConfirmButton: false, customClass: { popup: "ie-alert", title: "ie-alert__title" },
      didOpen: popup => { popup.setAttribute("dir", direction.value); Swal.showLoading() },
    })
  }

  async function close() {
    if (import.meta.client) (await import("sweetalert2")).default.close()
  }

  function toast(message: string, kind: AlertKind = "success") {
    toastService.show(safeMessage(message), kind === "error" ? "err" : kind === "warning" ? "warn" : kind === "info" ? "info" : "ok")
  }

  return {
    success: (message: string, title?: string) => fire("success", message, title),
    error: (message: string, title?: string) => fire("error", message, title),
    warning: (message: string, title?: string) => fire("warning", message, title),
    info: (message: string, title?: string) => fire("info", message, title),
    confirm, loading, toast, close,
  }
}
