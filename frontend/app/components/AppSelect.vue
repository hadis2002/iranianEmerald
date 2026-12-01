<script setup lang="ts">
import { registerSelectCloser, unregisterSelectCloser } from "~/utils/selectRegistry"

export type AppSelectOption = {
  value: string
  label: string
  disabled?: boolean
}

defineOptions({ inheritAttrs: false })

const props = withDefaults(defineProps<{
  modelValue?: string | number | null
  options?: AppSelectOption[]
  placeholder?: string
  disabled?: boolean
  loading?: boolean
  searchable?: boolean
  required?: boolean
  name?: string
  testid?: string
  size?: "sm" | "md"
  invalid?: boolean
  ariaLabel?: string
}>(), {
  options: () => [],
  size: "md",
})

const emit = defineEmits<{
  "update:modelValue": [string]
  change: [string]
}>()

const { t } = useI18n()
const attrs = useAttrs()

const open = ref(false)
const query = ref("")
const active = ref(-1)
const rootRef = ref<HTMLElement | null>(null)
const triggerRef = ref<HTMLButtonElement | null>(null)
const panelRef = ref<HTMLElement | null>(null)
const searchRef = ref<HTMLInputElement | null>(null)
const listRef = ref<HTMLElement | null>(null)
const panelStyle = ref<Record<string, string>>({})
const uid = `app-select-${Math.random().toString(36).slice(2, 9)}`
const PANEL_GAP = 6
const PANEL_Z_INDEX = "320"

const current = computed(() => String(props.modelValue ?? ""))
const selected = computed(() => props.options.find((item) => item.value === current.value) || null)
const displayLabel = computed(() => {
  if (props.loading && !selected.value) return t("loading")
  return selected.value?.label || props.placeholder || ""
})

function fold(value: string) {
  return value
    .toLocaleLowerCase()
    .normalize("NFD")
    .replace(/\p{M}/gu, "")
    .replace(/ı/g, "i")
}

const visibleOptions = computed(() => {
  const q = fold(query.value.trim())
  const list = props.options.filter((item) => item.value !== "" || !item.disabled)
  if (!q) return list
  return list.filter((item) => fold(item.label).includes(q) || fold(item.value).includes(q))
})

const nativeOptions = computed(() => {
  const hasEmpty = props.options.some((item) => item.value === "")
  if (props.placeholder && !hasEmpty) {
    return [{ value: "", label: props.placeholder, disabled: true }, ...props.options]
  }
  return props.options
})

function placePanel() {
  const trigger = triggerRef.value
  if (!trigger || !import.meta.client) return
  const rect = trigger.getBoundingClientRect()
  const vw = window.innerWidth
  const vh = window.innerHeight
  const gutter = 8
  const rtl = document.documentElement.getAttribute("dir") === "rtl"
  const preferred = Math.max(rect.width, props.size === "sm" ? 168 : 220)
  const width = Math.min(preferred, vw - gutter * 2)
  let left = rtl ? rect.right - width : rect.left
  left = Math.max(gutter, Math.min(left, vw - width - gutter))
  const spaceBelow = vh - rect.bottom - PANEL_GAP
  const spaceAbove = rect.top - PANEL_GAP
  const openUp = spaceBelow < 168 && spaceAbove > spaceBelow
  const maxH = Math.min(320, Math.max(120, openUp ? spaceAbove : spaceBelow), vh * 0.55)
  const top = openUp ? undefined : Math.round(rect.bottom + PANEL_GAP)
  const bottom = openUp ? Math.round(vh - rect.top + PANEL_GAP) : undefined
  panelStyle.value = {
    position: "fixed",
    top: top !== undefined ? `${top}px` : "auto",
    bottom: bottom !== undefined ? `${bottom}px` : "auto",
    left: `${Math.round(left)}px`,
    width: `${Math.round(width)}px`,
    maxHeight: `${Math.round(maxH)}px`,
    zIndex: PANEL_Z_INDEX,
    visibility: "visible",
  }
}

function schedulePlacePanel() {
  if (!import.meta.client) return
  placePanel()
  nextTick(() => {
    placePanel()
    requestAnimationFrame(() => {
      placePanel()
      scrollActive()
    })
  })
}

function close() {
  if (!open.value) return
  open.value = false
  query.value = ""
  active.value = -1
  unregisterSelectCloser(close)
}

function openPanel() {
  if (props.disabled || props.loading) return
  registerSelectCloser(close)
  const idx = visibleOptions.value.findIndex((item) => item.value === current.value)
  active.value = idx >= 0 ? idx : visibleOptions.value.findIndex((item) => !item.disabled)
  panelStyle.value = {
    position: "fixed",
    top: "0",
    left: "0",
    width: "0",
    maxHeight: "0",
    overflow: "hidden",
    visibility: "hidden",
    zIndex: PANEL_Z_INDEX,
  }
  open.value = true
  schedulePlacePanel()
  nextTick(() => {
    if (props.searchable) searchRef.value?.focus()
    else triggerRef.value?.focus()
  })
}

function toggle() {
  if (open.value) close()
  else openPanel()
}

function choose(option: AppSelectOption) {
  if (option.disabled) return
  if (option.value !== current.value) {
    emit("update:modelValue", option.value)
    emit("change", option.value)
  }
  close()
  nextTick(() => triggerRef.value?.focus())
}

function onNative(event: Event) {
  const value = (event.target as HTMLSelectElement).value
  if (value !== current.value) {
    emit("update:modelValue", value)
    emit("change", value)
  }
  close()
}

function move(delta: number) {
  const items = visibleOptions.value
  if (!items.length) return
  let idx = active.value
  for (let i = 0; i < items.length; i++) {
    idx = (idx + delta + items.length) % items.length
    if (!items[idx]?.disabled) break
  }
  active.value = idx
  scrollActive()
}

function scrollActive() {
  const list = listRef.value
  const el = list?.querySelector<HTMLElement>(`[data-index="${active.value}"]`)
  if (!list || !el) return
  const elTop = el.offsetTop
  const elBottom = elTop + el.offsetHeight
  if (elTop < list.scrollTop) list.scrollTop = elTop
  else if (elBottom > list.scrollTop + list.clientHeight) list.scrollTop = elBottom - list.clientHeight
}

function onTriggerKey(event: KeyboardEvent) {
  if (props.disabled || props.loading) return
  if (["ArrowDown", "ArrowUp", "Enter", " "].includes(event.key)) {
    event.preventDefault()
    if (!open.value) {
      openPanel()
      return
    }
    if (event.key === "ArrowDown") move(1)
    if (event.key === "ArrowUp") move(-1)
    if (event.key === "Enter" || event.key === " ") {
      const option = visibleOptions.value[active.value]
      if (option) choose(option)
    }
  } else if (event.key === "Escape" && open.value) {
    event.preventDefault()
    close()
  } else if (event.key === "Home" && open.value) {
    event.preventDefault()
    active.value = visibleOptions.value.findIndex((item) => !item.disabled)
    scrollActive()
  } else if (event.key === "End" && open.value) {
    event.preventDefault()
    const items = visibleOptions.value
    for (let i = items.length - 1; i >= 0; i--) {
      if (!items[i]?.disabled) {
        active.value = i
        break
      }
    }
    scrollActive()
  }
}

function onSearchKey(event: KeyboardEvent) {
  if (["ArrowDown", "ArrowUp", "Enter", "Escape"].includes(event.key)) {
    event.stopPropagation()
  }
  if (event.key === "ArrowDown") {
    event.preventDefault()
    move(1)
  } else if (event.key === "ArrowUp") {
    event.preventDefault()
    move(-1)
  } else if (event.key === "Enter") {
    event.preventDefault()
    const option = visibleOptions.value[active.value]
    if (option) choose(option)
  } else if (event.key === "Escape") {
    event.preventDefault()
    close()
    triggerRef.value?.focus()
  }
}

function onDocPointer(event: PointerEvent) {
  const target = event.target as Node | null
  if (!target) return
  if (rootRef.value?.contains(target) || panelRef.value?.contains(target)) return
  close()
}

function onWin() {
  if (open.value) placePanel()
}

watch(() => query.value, () => {
  active.value = visibleOptions.value.findIndex((item) => !item.disabled)
})

watch(() => props.options, () => {
  if (open.value) nextTick(placePanel)
})

onMounted(() => {
  document.addEventListener("pointerdown", onDocPointer, true)
  window.addEventListener("resize", onWin)
  window.addEventListener("scroll", onWin, true)
})

onUnmounted(() => {
  document.removeEventListener("pointerdown", onDocPointer, true)
  window.removeEventListener("resize", onWin)
  window.removeEventListener("scroll", onWin, true)
  unregisterSelectCloser(close)
})
</script>

<template>
  <div
    ref="rootRef"
    class="app-select"
    :class="[{ 'is-open': open, 'is-invalid': invalid, 'is-sm': size === 'sm' }, attrs.class]"
  >
    <select
      class="app-select-native"
      :value="current"
      :required="required"
      :disabled="disabled"
      :name="name"
      :data-testid="testid"
      tabindex="-1"
      aria-hidden="true"
      @change="onNative"
    >
      <option
        v-for="item in nativeOptions"
        :key="`n-${item.value}`"
        :value="item.value"
        :disabled="item.disabled"
      >
        {{ item.label }}
      </option>
    </select>
    <button
      ref="triggerRef"
      type="button"
      class="app-select-trigger"
      :class="{ 'is-placeholder': !selected }"
      :disabled="disabled || loading"
      role="combobox"
      :aria-expanded="open"
      aria-haspopup="listbox"
      :aria-controls="uid"
      :aria-label="ariaLabel"
      :data-testid="testid ? `${testid}-trigger` : undefined"
      @click="toggle"
      @keydown="onTriggerKey"
    >
      <span class="app-select-value">{{ displayLabel }}</span>
      <span v-if="loading" class="app-select-spinner" aria-hidden="true" />
      <svg class="app-select-chevron" viewBox="0 0 20 20" fill="none" aria-hidden="true">
        <path d="M5 7.5 10 12.5 15 7.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" />
      </svg>
    </button>
    <Teleport to="body">
      <Transition name="app-select-panel">
        <div
          v-if="open"
          :id="uid"
          ref="panelRef"
          class="app-select-panel"
          data-testid="app-select-panel"
          :style="panelStyle"
          @keydown="onTriggerKey"
        >
          <div v-if="searchable" class="app-select-search">
            <input
              ref="searchRef"
              v-model="query"
              type="search"
              class="app-select-search-input"
              :placeholder="t('select.search')"
              autocomplete="off"
              @keydown="onSearchKey"
            />
          </div>
          <div v-if="loading" class="app-select-state">{{ t('loading') }}</div>
          <div v-else-if="!visibleOptions.length" class="app-select-state">
            {{ query ? t('select.noResults') : t('select.empty') }}
          </div>
          <ul v-else ref="listRef" class="app-select-list" role="listbox">
            <li
              v-for="(item, index) in visibleOptions"
              :key="item.value"
              :data-index="index"
              role="option"
              class="app-select-option"
              :class="{
                'is-active': index === active,
                'is-selected': item.value === current,
                'is-disabled': item.disabled,
              }"
              :aria-selected="item.value === current"
              :aria-disabled="item.disabled"
              @mousedown.prevent="choose(item)"
              @mouseenter="!item.disabled && (active = index)"
            >
              <span class="app-select-option-label">{{ item.label }}</span>
              <svg v-if="item.value === current" class="app-select-check" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                <path d="M4.5 10.5 8 14l7.5-8" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" />
              </svg>
            </li>
          </ul>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>
