<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const loc = useLocLabel()
const { rows, loading, q, load, run, request, dialogOpen } = useAdminPage<any>()
const form = reactive({
  code: "",
  title_json: emptyI18n(),
  min_weight_g: 250,
  max_weight_g: 2000,
  min_qty: 1,
  max_qty: 20,
  extra_price: "0",
  allowed_channels: ["retail"],
  is_active: true,
})
onMounted(() => load("/api/v1/admin/packaging"))

function openCreate() {
  Object.assign(form, {
    code: "",
    title_json: emptyI18n(),
    min_weight_g: 250,
    max_weight_g: 2000,
    min_qty: 1,
    max_qty: 20,
    extra_price: "0",
    allowed_channels: ["retail"],
    is_active: true,
  })
  dialogOpen.value = true
}

async function create() {
  await run(async () => {
    await request("/api/v1/admin/packaging", {
      method: "POST",
      body: { ...form, extra_price: form.extra_price },
    })
    dialogOpen.value = false
    await load("/api/v1/admin/packaging")
  }, "admin.created")
}

async function save(row: any) {
  await run(async () => {
    await request(`/api/v1/admin/packaging/${row.id}`, {
      method: "PATCH",
      body: {
        title_json: row.title_i18n,
        description_json: row.description_i18n || {},
        material_json: row.material_i18n || {},
        min_weight_g: row.min_weight_g,
        max_weight_g: row.max_weight_g,
        min_qty: row.min_qty,
        max_qty: row.max_qty,
        allowed_channels: row.allowed_channels,
        extra_price: row.extra_price,
        is_active: row.is_active,
      },
    })
  })
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.packaging') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" :create-label="t('actions.create')" @create="openCreate" />
    <article v-for="row in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="row.id" class="card mt-4 grid gap-3 p-5 md:grid-cols-4">
      <p class="font-medium md:col-span-4">{{ row.code }} · {{ loc(row.title_i18n) }}</p>
      <AdminLocaleFields v-model="row.title_i18n" class="md:col-span-4" />
      <input v-model.number="row.min_weight_g" class="field" :placeholder="t('admin.minWeight')" />
      <input v-model.number="row.max_weight_g" class="field" :placeholder="t('admin.maxWeight')" />
      <input v-model="row.extra_price" class="field" :placeholder="t('admin.extraPrice')" />
      <label class="flex items-center gap-2 text-sm"><input v-model="row.is_active" type="checkbox" /> {{ t('admin.isActive') }}</label>
      <button class="btn btn-ghost md:col-span-4" @click="save(row)">{{ t('actions.save') }}</button>
    </article>
    <AdminDialog :open="dialogOpen" :title="t('actions.create')" @close="dialogOpen = false">
      <form class="space-y-3" @submit.prevent="create">
        <input v-model="form.code" required class="field" :placeholder="t('admin.code')" />
        <AdminLocaleFields v-model="form.title_json" required />
        <input v-model.number="form.min_weight_g" class="field" :placeholder="t('admin.minWeight')" />
        <input v-model.number="form.max_weight_g" class="field" :placeholder="t('admin.maxWeight')" />
        <button class="btn btn-primary">{{ t('actions.submit') }}</button>
      </form>
    </AdminDialog>
  </div>
</template>
