<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const loc = useLocLabel()
const { rows, loading, q, load, run, request, dialogOpen } = useAdminPage<any>()
const editing = ref<any>(null)
const form = reactive({ title_json: emptyI18n(), body_json: emptyI18n(), is_published: true })
onMounted(() => load("/api/v1/admin/pages"))

function openEdit(row: any) {
  editing.value = row
  Object.assign(form, { title_json: ensureI18n(row.title_i18n), body_json: ensureI18n(row.body_i18n), is_published: true })
  dialogOpen.value = true
}
async function save() {
  if (!editing.value) return
  await run(async () => {
    await request(`/api/v1/admin/pages/${editing.value.slug}`, {
      method: "PATCH",
      body: { title_json: form.title_json, body_json: form.body_json, seo_json: {}, is_published: form.is_published },
    })
    dialogOpen.value = false
    await load("/api/v1/admin/pages")
  })
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.pages') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <article v-for="row in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="row.id" class="card mt-3 flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
      <span>{{ row.slug }} · {{ loc(row.title_i18n) }}</span>
      <button class="btn btn-ghost" @click="openEdit(row)">{{ t('actions.edit') }}</button>
    </article>
    <AdminDialog :open="dialogOpen" :title="t('actions.edit')" @close="dialogOpen = false">
      <form class="space-y-3" @submit.prevent="save">
        <AdminLocaleFields v-model="form.title_json" required />
        <AdminLocaleFields v-model="form.body_json" multiline required />
        <label class="flex items-center gap-2 text-sm"><input v-model="form.is_published" type="checkbox" /> {{ t('admin.published') }}</label>
        <button class="btn btn-primary">{{ t('actions.save') }}</button>
      </form>
    </AdminDialog>
  </div>
</template>
