<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { rows, loading, q, load, run, request } = useAdminPage<any>()
const amount = ref("1800000")
const note = ref("")
onMounted(() => load("/api/v1/admin/pricing"))

async function create() {
  await run(async () => {
    await request("/api/v1/admin/pricing", {
      method: "POST",
      body: { amount: amount.value, currency: "IRR", channel: "retail", status: "active", note: note.value || undefined },
    })
    await load("/api/v1/admin/pricing")
  }, "admin.created")
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.pricing') }}</h1>
    <p class="mt-2 text-sm text-[var(--muted)]">{{ t('admin.singlePriceHint') }}</p>
    <form class="card mt-6 grid gap-3 p-5 md:grid-cols-2" @submit.prevent="create">
      <input v-model="amount" required class="field" :placeholder="t('admin.newPrice')" />
      <input v-model="note" class="field" :placeholder="t('admin.note')" />
      <button class="btn btn-primary md:col-span-2">{{ t('actions.create') }}</button>
    </form>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <ul class="mt-6 space-y-2">
      <li v-for="p in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="p.id" class="card p-4">
        {{ p.amount }} {{ p.currency }} · {{ t(`status.${p.status}`) }} · {{ p.effective_from }}
      </li>
    </ul>
  </div>
</template>
