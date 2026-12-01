<script setup lang="ts">
const { t } = useI18n()
const model = defineModel<Record<string, string>>({ required: true })
const props = withDefaults(defineProps<{ multiline?: boolean; required?: boolean }>(), {
  multiline: false,
  required: false,
})
const langs = ["fa", "en", "ar", "tr"] as const
</script>

<template>
  <div class="grid gap-3 md:grid-cols-2">
    <label v-for="code in langs" :key="code" class="block">
      <span class="mb-1 block text-xs text-[var(--muted)]">{{ t(`lang.${code}`) }}</span>
      <textarea
        v-if="props.multiline"
        v-model="model[code]"
        class="field min-h-24"
        :required="props.required && code === 'fa'"
      />
      <input
        v-else
        v-model="model[code]"
        class="field"
        :required="props.required && code === 'fa'"
      />
    </label>
  </div>
</template>
