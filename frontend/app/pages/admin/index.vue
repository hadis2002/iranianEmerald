<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { request } = useApi()
const { t } = useI18n()
const { show } = useToast()
const metrics = ref<any>({})
const loading = ref(true)
const keys = ["revenue", "orders", "pending_orders", "successful_payments", "failed_payments", "wholesale_requests", "export_requests", "open_tickets"]
onMounted(async () => {
  try {
    metrics.value = await request("/api/v1/admin/dashboard")
  } catch (err: any) {
    show(err.message || t("errors.generic"), "err")
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.dashboard') }}</h1>
    <p v-if="loading" class="mt-6 text-sm text-[var(--muted)]">{{ t('loading') }}</p>
    <div class="mt-8 grid gap-4 min-[480px]:grid-cols-2 xl:grid-cols-4">
      <article v-for="key in keys" :key="key" class="card p-5">
        <p class="text-xs uppercase tracking-widest text-[var(--muted)]">{{ t(`admin.metrics.${key}`) }}</p>
        <p class="mt-2 font-display text-3xl">{{ metrics[key] ?? "—" }}</p>
      </article>
    </div>
  </div>
</template>
