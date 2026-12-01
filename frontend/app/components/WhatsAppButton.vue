<script setup lang="ts">
const props = defineProps<{ context?: "retail" | "wholesale" | "export" }>()
const { t } = useI18n()
const { request } = useApi()
const number = ref("")
onMounted(async () => {
  try {
    const cfg = await request<any>("/api/v1/public-config")
    number.value = String(cfg.whatsapp_number || "").replace(/[^\d]/g, "")
  } catch {
    number.value = ""
  }
})
const messages: Record<string, string> = {
  retail: "سلام، برای خرید باقلوای دامغانی راهنمایی می‌خواستم.",
  wholesale: "سلام، برای ثبت سفارش عمده باقلوای دامغانی درخواست دارم.",
  export: "سلام، برای صادرات باقلوای دامغانی درخواست دارم.",
}
const href = computed(() => {
  if (!number.value) return ""
  const text = encodeURIComponent(messages[props.context || "retail"])
  return `https://wa.me/${number.value}?text=${text}`
})
</script>

<template>
  <a v-if="href" :href="href" target="_blank" rel="noopener" class="btn btn-ghost">{{ t('actions.whatsapp') }}</a>
</template>
