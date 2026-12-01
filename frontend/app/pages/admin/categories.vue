<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const loc = useLocLabel()
const { rows, loading, q, load, run, request, dialogOpen, askConfirm, acceptConfirm, confirm } = useAdminPage<any>()
const editing = ref<any>(null)
const form = reactive({ slug: "", title_json: emptyI18n() })
onMounted(() => load("/api/v1/admin/categories"))

function openCreate() {
  editing.value = null
  Object.assign(form, { slug: "", title_json: emptyI18n() })
  dialogOpen.value = true
}
function openEdit(row: any) {
  editing.value = row
  Object.assign(form, { slug: row.slug, title_json: ensureI18n(row.title_i18n) })
  dialogOpen.value = true
}
async function save() {
  await run(async () => {
    if (editing.value) await request(`/api/v1/admin/categories/${editing.value.id}`, { method: "PATCH", body: form })
    else await request("/api/v1/admin/categories", { method: "POST", body: form })
    dialogOpen.value = false
    await load("/api/v1/admin/categories")
  }, editing.value ? "admin.updated" : "admin.created")
}
function remove(row: any) {
  askConfirm(t("admin.confirmDelete"), row.slug, async () => {
    await run(async () => {
      await request(`/api/v1/admin/categories/${row.id}`, { method: "DELETE" })
      await load("/api/v1/admin/categories")
    }, "admin.updated")
  })
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.categories') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" :create-label="t('actions.create')" @create="openCreate" />
    <article v-for="row in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="row.id" class="card mt-3 flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
      <span>{{ row.slug }} · {{ loc(row.title_i18n) }}</span>
      <div class="flex flex-wrap gap-2">
        <button class="btn btn-ghost" @click="openEdit(row)">{{ t('actions.edit') }}</button>
        <button class="btn btn-ghost" @click="remove(row)">{{ t('actions.delete') }}</button>
      </div>
    </article>
    <AdminDialog :open="dialogOpen" :title="editing ? t('actions.edit') : t('actions.create')" @close="dialogOpen = false">
      <form class="space-y-3" @submit.prevent="save">
        <input v-model="form.slug" required class="field" :placeholder="t('admin.slug')" />
        <AdminLocaleFields v-model="form.title_json" required />
        <button class="btn btn-primary">{{ t('actions.save') }}</button>
      </form>
    </AdminDialog>
    <AdminConfirm :open="confirm.open" :title="confirm.title" :body="confirm.body" @cancel="confirm.open = false" @confirm="acceptConfirm()" />
  </div>
</template>
