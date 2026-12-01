const ALLOWED_EXT = new Set([".jpg", ".jpeg", ".png", ".webp", ".pdf"])
const IMAGE_EXT = new Set([".jpg", ".jpeg", ".png", ".webp"])
const MAX_MB = 8

function fileExtension(name: string): string {
  const dot = name.lastIndexOf(".")
  return dot >= 0 ? name.slice(dot).toLowerCase() : ""
}

function isImageFile(f: File): boolean {
  if (f.type.startsWith("image/")) return true
  return IMAGE_EXT.has(fileExtension(f.name))
}

function isPdfFile(f: File): boolean {
  if (f.type === "application/pdf") return true
  return fileExtension(f.name) === ".pdf"
}

export function useReceiptPicker() {
  const { t } = useI18n()
  const file = shallowRef<File | null>(null)
  const previewUrl = ref<string | null>(null)
  const error = ref("")
  const picking = ref(false)

  function clearPreview() {
    if (previewUrl.value) {
      URL.revokeObjectURL(previewUrl.value)
      previewUrl.value = null
    }
  }

  function clear() {
    clearPreview()
    file.value = null
    error.value = ""
  }

  function validate(f: File): string | null {
    const ext = fileExtension(f.name || "receipt")
    if (!ALLOWED_EXT.has(ext)) {
      return t("checkout.receiptInvalidType")
    }
    if (f.size > MAX_MB * 1024 * 1024) {
      return t("checkout.receiptTooLarge", { mb: MAX_MB })
    }
    return null
  }

  function setFile(next: File | null) {
    error.value = ""
    if (!next) {
      clearPreview()
      file.value = null
      return
    }
    const err = validate(next)
    if (err) {
      clearPreview()
      file.value = null
      error.value = err
      return
    }
    clearPreview()
    file.value = next
    if (isImageFile(next)) {
      const picked = next
      queueMicrotask(() => {
        if (file.value === picked) {
          previewUrl.value = URL.createObjectURL(picked)
        }
      })
    }
  }

  function onInputChange(e: Event) {
    const input = e.target as HTMLInputElement
    picking.value = true
    try {
      const picked = input.files?.[0] ?? null
      setFile(picked)
    } finally {
      picking.value = false
      nextTick(() => {
        input.value = ""
      })
    }
  }

  const displayName = computed(() => file.value?.name ?? "")
  const isPdf = computed(() => (file.value ? isPdfFile(file.value) : false))
  const isImage = computed(() => (file.value ? isImageFile(file.value) : false))

  onBeforeUnmount(() => clearPreview())

  return {
    file,
    previewUrl,
    error,
    picking,
    displayName,
    isPdf,
    isImage,
    setFile,
    clear,
    onInputChange,
    maxMb: MAX_MB,
  }
}
