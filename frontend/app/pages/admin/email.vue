<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { request } = useApi()
const { t } = useI18n()
const { show } = useToast()
const data = ref<any>({})
const items = ref<any[]>([])
const status = ref("")
const eventType = ref("")
const search = ref("")
const loading = ref(false)
async function loadOutbox() {
  loading.value = true
  try {
    const query = new URLSearchParams()
    if (status.value) query.set("status", status.value)
    if (eventType.value) query.set("event_type", eventType.value)
    if (search.value.trim()) query.set("q", search.value.trim())
    const result = await request<any>(`/api/v1/admin/email-outbox?${query}`)
    items.value = result.items || []
  } catch (err: any) { show(err.message || t("errors.generic"), "err") }
  finally { loading.value = false }
}
async function retry(item: any) {
  try { await request(`/api/v1/admin/email-outbox/${item.id}/retry`, { method: "POST" }); await loadOutbox() }
  catch (err: any) { show(err.message || t("errors.generic"), "err") }
}
onMounted(async () => {
  try {
    data.value = await request("/api/v1/admin/settings")
  } catch (err: any) {
    show(err.message || t("errors.generic"), "err")
  }
  await loadOutbox()
})
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.email') }}</h1>
    <article class="card mt-6 space-y-2 p-6">
      <p>{{ t('admin.enabled') }}: {{ data.email_enabled ? t('admin.on') : t('admin.off') }}</p>
      <p class="text-sm text-[var(--muted)]">{{ t('admin.emailHint') }}</p>
    </article>
    <article class="card mt-6 p-4 sm:p-6">
      <div class="grid gap-3 md:grid-cols-4">
        <select v-model="status" class="field"><option value="">{{ t('admin.emailOutbox.allStatuses') }}</option><option v-for="s in ['pending','processing','retrying','sent','dead','expired']" :key="s">{{ s }}</option></select>
        <input v-model="eventType" class="field" :placeholder="t('admin.emailOutbox.eventType')" />
        <input v-model="search" class="field" :placeholder="t('admin.emailOutbox.recipient')" />
        <button class="btn btn-primary" :disabled="loading" @click="loadOutbox">{{ loading ? '…' : t('admin.emailOutbox.filter') }}</button>
      </div>
      <div class="mt-5 overflow-x-auto">
        <table class="w-full min-w-[780px] text-sm"><thead><tr class="text-start text-[var(--muted)]"><th class="p-2">{{ t('admin.emailOutbox.event') }}</th><th class="p-2">{{ t('admin.emailOutbox.recipient') }}</th><th class="p-2">{{ t('admin.emailOutbox.language') }}</th><th class="p-2">{{ t('admin.emailOutbox.status') }}</th><th class="p-2">{{ t('admin.emailOutbox.attempts') }}</th><th class="p-2">{{ t('admin.emailOutbox.nextAttempt') }}</th><th class="p-2">{{ t('admin.emailOutbox.error') }}</th><th class="p-2"></th></tr></thead>
          <tbody><tr v-for="item in items" :key="item.id" class="border-t" style="border-color:var(--line)"><td class="p-2">{{ item.event_type }}</td><td class="p-2">{{ item.recipient }}</td><td class="p-2">{{ item.language }}</td><td class="p-2">{{ item.status }}</td><td class="p-2">{{ item.attempt_count }}/{{ item.max_attempts }}</td><td class="p-2">{{ item.next_attempt_at || '—' }}</td><td class="max-w-xs truncate p-2" :title="item.last_error">{{ item.last_error || '—' }}</td><td class="p-2"><button v-if="item.status === 'dead'" class="btn btn-ghost !py-1" @click="retry(item)">{{ t('admin.emailOutbox.retry') }}</button></td></tr></tbody>
        </table>
        <p v-if="!items.length" class="py-8 text-center text-[var(--muted)]">{{ t('admin.emailOutbox.empty') }}</p>
      </div>
    </article>
  </div>
</template>
