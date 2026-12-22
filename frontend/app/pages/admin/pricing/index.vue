<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { rows, loading, q, load, run, request } = useAdminPage<any>()
const amount = ref("")
const market = ref("retail")
const note = ref("")
const start = ref("")
const end = ref("")
const alerts = useAlert()
onMounted(() => load("/api/v1/admin/pricing"))

async function create() {
  if (!await alerts.confirm(t("priceWindow.confirm"))) return
  await run(async () => {
    await request("/api/v1/admin/pricing", {
      method: "POST",
      body: { amount: amount.value, currency: ["retail", "wholesale"].includes(market.value) ? "IRR" : "USD", channel: market.value.split("_")[0], effective_from: start.value ? new Date(start.value).toISOString() : undefined,
        effective_to: end.value ? new Date(end.value).toISOString() : undefined, note: note.value || undefined },
    })
    await load("/api/v1/admin/pricing")
  }, "admin.created")
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.pricing') }}</h1>

    <form class="card mt-6 grid gap-3 p-5 md:grid-cols-2" @submit.prevent="create">
      <select v-model="market" class="field" :aria-label="t('research.subject')">
        <option v-for="key in ['retail','retail_foreign','wholesale','wholesale_foreign','export']" :key="key" :value="key">{{ t('trade.' + key) }}</option>
      </select>
      <input v-model="amount" required class="field" :placeholder="t('admin.newPrice')" />
      <label>{{ t("priceWindow.from") }}<input type="datetime-local" class="field" v-model="start" /></label>
      <label>{{ t("priceWindow.to") }}<input type="datetime-local" class="field" v-model="end" :min="start" /></label>
      <input maxlength="255" v-model="note" class="field" :placeholder="t('admin.note')" />
      <button class="btn btn-primary md:col-span-2">{{ t('actions.create') }}</button>
    </form>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <ul class="mt-6 space-y-2">
      <li v-for="p in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="p.id" class="card p-4">
        {{ t("orders.kind." + p.channel) }} · {{ p.amount }} {{ p.currency }} · {{ t(`status.${p.status}`) }} · {{ p.effective_from }}
      </li>
    </ul>
    <ResearchProposals />
  </div>
</template>
