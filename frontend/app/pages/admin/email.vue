<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { request } = useApi()
const { t } = useI18n()
const { show } = useToast()
const data = ref<any>({})
onMounted(async () => {
  try {
    data.value = await request("/api/v1/admin/settings")
  } catch (err: any) {
    show(err.message || t("errors.generic"), "err")
  }
})
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.email') }}</h1>
    <article class="card mt-6 space-y-2 p-6">
      <p>{{ t('admin.enabled') }}: {{ data.email_enabled ? t('admin.on') : t('admin.off') }}</p>
      <p class="text-sm text-[var(--muted)]">{{ t('admin.emailHint') }}</p>
    </article>
  </div>
</template>
