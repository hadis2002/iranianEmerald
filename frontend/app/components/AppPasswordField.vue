<script setup lang="ts">
const props = withDefaults(
  defineProps<{
    modelValue: string
    label: string
    name?: string
    autocomplete?: string
    placeholder?: string
    invalid?: boolean
    minlength?: number
    required?: boolean
  }>(),
  { required: true },
)
const emit = defineEmits<{ "update:modelValue": [string] }>()
const { t } = useI18n()
const visible = ref(false)
const inputId = useId()

function toggleVisible(event: MouseEvent) {
  event.preventDefault()
  event.stopPropagation()
  visible.value = !visible.value
}
</script>

<template>
  <label class="block text-sm" :for="inputId">
    {{ label }}
    <span class="relative mt-1 block">
      <input
        :id="inputId"
        :value="modelValue"
        :type="visible ? 'text' : 'password'"
        :name="name"
        :autocomplete="autocomplete || 'new-password'"
        :required="required"
        :minlength="minlength"
        maxlength="128"
        class="field pe-11"
        :class="{ 'field-invalid': invalid }"
        :placeholder="placeholder || label"
        @input="emit('update:modelValue', ($event.target as HTMLInputElement).value)"
      />
      <button
        type="button"
        tabindex="-1"
        data-testid="password-visibility-toggle"
        class="absolute end-2 top-1/2 z-20 flex h-8 w-8 -translate-y-1/2 cursor-pointer items-center justify-center rounded-md text-[var(--muted)] hover:text-[var(--foreground)]"
        :aria-label="visible ? t('auth.hidePassword') : t('auth.showPassword')"
        :aria-pressed="visible"
        @click="toggleVisible"
      >
        <svg v-if="!visible" class="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
          <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z" stroke-linecap="round" stroke-linejoin="round" />
          <circle cx="12" cy="12" r="3" />
        </svg>
        <svg v-else class="h-5 w-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
          <path d="M3 3l18 18" stroke-linecap="round" />
          <path d="M10.58 10.58A3 3 0 0 0 12 15a3 3 0 0 0 2.42-4.42M9.88 4.24A10.94 10.94 0 0 1 12 4c6.5 0 10 7 10 7a18.45 18.45 0 0 1-4.06 5.06M6.61 6.61C4.09 8.27 2.35 10.6 2 12s3.5 7 10 7a10.94 10.94 0 0 0 4.12-.76" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </button>
    </span>
  </label>
</template>
