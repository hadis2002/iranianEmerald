<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { request } = useApi()
const { t } = useI18n()
const { show } = useToast()
const data = ref<any>({})
const note = ref("")
const loading = ref(true)
onMounted(load)
async function load() {
  try {
    data.value = await request("/api/v1/admin/settings")
  } catch (err: any) {
    show(err.message || t("errors.generic"), "err")
  } finally {
    loading.value = false
  }
}
async function saveCms() {
  try {
    await request("/api/v1/admin/settings/ops-notes", { method: "PATCH", body: { note: note.value } })
    show(t("admin.saved"), "ok")
    await load()
  } catch (err: any) {
    show(err.message || t("errors.generic"), "err")
  }
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.settings') }}</h1>
    <PublicationEditor />
    <ReceivingEditor />
    <p v-if="loading" class="mt-4 text-sm text-[var(--muted)]">{{ t('loading') }}</p>
    <div class="mt-6 grid gap-4 md:grid-cols-2">
      <article class="card p-5">
        <h2 class="font-medium">{{ t('admin.telegram') }}</h2>
        <p class="mt-2 text-sm">{{ data.telegram_enabled ? t('admin.on') : t('admin.off') }} · {{ data.telegram_configured ? t('admin.configured') : t('admin.envEmpty') }}</p>
      </article>
      <article class="card p-5">
        <h2 class="font-medium">{{ t('admin.email') }}</h2>
        <p class="mt-2 text-sm">{{ data.email_enabled ? t('admin.on') : t('admin.off') }}</p>
      </article>
      <article class="card p-5">
        <h2 class="font-medium">{{ t('trade.cryptoTransfer') }}</h2>
        <p class="mt-2 text-sm">{{ t('admin.configured') }} · {{ data.crypto_enabled ? t('admin.on') : t('admin.off') }}</p>
      </article>
      <article class="card p-5">
        <h2 class="font-medium">{{ t('admin.frontendUrl') }}</h2>
        <p class="mt-2 break-all text-sm">{{ data.frontend_url }}</p>
      </article>
    </div>
    <p class="mt-6 text-sm text-[var(--muted)]">{{ t('admin.secretsNote') }}</p>
    <form class="card mt-6 space-y-3 p-5" @submit.prevent="saveCms">
      <input v-model="note" class="field" :placeholder="t('admin.opsNotes')" />
      <button class="btn btn-primary">{{ t('actions.save') }}</button>
    </form>
  </div>
</template>
