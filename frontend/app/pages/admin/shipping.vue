<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const loc = useLocLabel()
const { rows, loading, q, load, run, request, dialogOpen } = useAdminPage<any>()
const form = reactive({
  code: "",
  title_json: emptyI18n(),
  channel: "retail",
  description_json: emptyI18n(),
  currency: "IRR",
  base_cost: "0",
  per_kg_cost: "0",
  countries: ["IR"],
  min_days: 1,
  max_days: 7,
  is_active: true,
})
onMounted(() => load("/api/v1/admin/shipping"))

async function create() {
  await run(async () => {
    await request("/api/v1/admin/shipping", {
      method: "POST",
      body: { ...form, countries: form.countries },
    })
    dialogOpen.value = false
    await load("/api/v1/admin/shipping")
  }, "admin.created")
}

async function save(row: any) {
  await run(async () => {
    await request(`/api/v1/admin/shipping/${row.id}`, {
      method: "PATCH",
      body: {
        title_json: row.title_i18n,
        description_json: row.description_i18n || {},
        channel: row.channel,
        currency: row.currency,
        base_cost: row.base_cost,
        per_kg_cost: row.per_kg_cost,
        countries: row.countries,
        min_days: row.min_days,
        max_days: row.max_days,
        is_active: row.is_active,
      },
    })
  })
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.shipping') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" :create-label="t('actions.create')" @create="dialogOpen = true" />
    <article v-for="row in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="row.id" class="card mt-4 grid gap-3 p-5 md:grid-cols-4">
      <p class="md:col-span-4 font-medium">{{ row.code }} · {{ loc(row.title_i18n) }}</p>
      <AdminLocaleFields v-model="row.title_i18n" class="md:col-span-4" />
      <AdminLocaleFields v-model="row.description_i18n" multiline class="md:col-span-4" />
      <ShippingFields :tariff="row" />
      <label class="flex items-center gap-2 text-sm"><input v-model="row.is_active" type="checkbox" /> {{ t('admin.isActive') }}</label>
      <button class="btn btn-ghost" @click="save(row)">{{ t('actions.save') }}</button>
    </article>
    <AdminDialog :open="dialogOpen" :title="t('actions.create')" @close="dialogOpen = false">
      <form class="space-y-3" @submit.prevent="create">
        <input v-model="form.code" required class="field" :placeholder="t('admin.code')" />
        <AdminLocaleFields v-model="form.title_json" required />
        <AdminLocaleFields v-model="form.description_json" multiline />
        <ShippingFields :tariff="form" />
        <button class="btn btn-primary">{{ t('actions.submit') }}</button>
      </form>
    </AdminDialog>
  </div>
</template>
