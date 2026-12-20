<script setup lang="ts">
const props = defineProps<{ value: string, label: string }>()
const { t } = useI18n()
const { show } = useToast()
async function copy() {
  try {
    await navigator.clipboard.writeText(props.value)
    show(t("receiving.copied"), "ok")
  } catch { show(t("errors.generic"), "err") }
}
</script>
<template><button type="button" class="btn btn-ghost" @click="copy">{{ label }}</button></template>
