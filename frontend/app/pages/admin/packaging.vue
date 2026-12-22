<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const loc = useLocLabel()
const { rows, loading, q, load, run, request, dialogOpen } = useAdminPage<any>()
const form = reactive({
  code: "",
  image: "",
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
    image: "",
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
      body: { ...form, image:form.image||null, extra_price: form.extra_price },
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
        image:row.image||null,
        description_json: row.description_i18n || {},
        material_json: row.material_i18n || {},
        min_weight_g: row.min_weight_g,
        max_weight_g: row.max_weight_g,
        min_qty: row.min_qty,
        max_qty: row.max_qty,
        allowed_channels: row.allowed_channels,
        extra_price: row.extra_price,
        details: row.details,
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
      <div class="md:col-span-4 flex flex-wrap gap-4">
        <label v-for="key in ['retail','retail_foreign','wholesale','wholesale_foreign','export']" :key="key"><input type="checkbox" v-model="row.allowed_channels" :value="key" /> {{ t('trade.' + key) }}</label>
      </div>
      <AdminLocaleFields v-model="row.title_i18n" class="md:col-span-4" />
      <label class="md:col-span-4">{{t('media.path')}}<input v-model="row.image" class="field" maxlength="250" dir="ltr" /></label>
      <label v-for="key in ['net_weight_g','gross_weight_g']" :key="key">{{t(key==='net_weight_g'?'media.netWeight':'media.grossWeight')}}<input v-model="row.details[key]" class="field" type="number" min="1" /></label>
      <input v-model.number="row.min_weight_g" class="field" :placeholder="t('admin.minWeight')" />
      <input v-model.number="row.max_weight_g" class="field" :placeholder="t('admin.maxWeight')" />
      <label v-for="key in ['tare_g','dimensions_cm','carton_cm','units_per_carton','protection']" :key="key">
        {{ t(key === 'dimensions_cm' ? 'packing.dimensions_cm' : 'commerce.'+key) }}
        <input class="field" v-model="row.details[key]" :type="['tare_g','units_per_carton'].includes(key) ? 'number' : 'text'" />
      </label>
      <label v-for="key in ['min_qty','max_qty']" :key="key">{{ t('workflow.'+key) }}<input type="number" min="1" class="field" v-model.number="row[key]" /></label>
      <input v-model="row.extra_price" class="field" :placeholder="t('admin.extraPrice')" />
      <label class="flex items-center gap-2 text-sm"><input v-model="row.is_active" type="checkbox" /> {{ t('admin.isActive') }}</label>
      <button class="btn btn-ghost md:col-span-4" @click="save(row)">{{ t('actions.save') }}</button>
    </article>
    <AdminDialog :open="dialogOpen" :title="t('actions.create')" @close="dialogOpen = false">
      <form class="space-y-3" @submit.prevent="create">
        <input v-model="form.code" required class="field" :placeholder="t('admin.code')" />
        <AdminLocaleFields v-model="form.title_json" required />
        <label>{{t('media.path')}}<input v-model="form.image" class="field" maxlength="250" dir="ltr" /></label>
        <label v-for="key in markets" :key="key"><input type="checkbox" v-model="form.allowed_channels" :value="key" /> {{ t('trade.'+key) }}</label>
        <input v-model="form.extra_price" class="field" :placeholder="t('admin.extraPrice')" />
        <input v-model.number="form.min_weight_g" class="field" :placeholder="t('admin.minWeight')" />
        <input v-model.number="form.max_weight_g" class="field" :placeholder="t('admin.maxWeight')" />
        <button class="btn btn-primary">{{ t('actions.submit') }}</button>
      </form>
    </AdminDialog>
  </div>
</template>
