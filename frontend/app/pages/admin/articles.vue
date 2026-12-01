<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const loc = useLocLabel()
const { rows, loading, q, load, run, request, dialogOpen } = useAdminPage<any>()
const cats = ref<any[]>([])
const editing = ref<any>(null)
const form = reactive({
  slug: "",
  title_json: emptyI18n(),
  excerpt_json: emptyI18n(),
  body_json: emptyI18n(),
  cover_image: "",
  category_id: "",
  is_published: true,
})
onMounted(async () => {
  await load("/api/v1/admin/articles")
  cats.value = await request("/api/v1/admin/categories")
})
function openCreate() {
  editing.value = null
  Object.assign(form, { slug: "", title_json: emptyI18n(), excerpt_json: emptyI18n(), body_json: emptyI18n(), cover_image: "", category_id: "", is_published: true })
  dialogOpen.value = true
}
function openEdit(row: any) {
  editing.value = row
  Object.assign(form, {
    slug: row.slug,
    title_json: ensureI18n(row.title_i18n),
    excerpt_json: ensureI18n(row.excerpt_i18n),
    body_json: ensureI18n(row.body_i18n),
    cover_image: row.cover_image || "",
    category_id: row.category_id || "",
    is_published: row.is_published,
  })
  dialogOpen.value = true
}
function payload() {
  return { ...form, category_id: form.category_id || null }
}
async function save() {
  await run(async () => {
    if (editing.value) await request(`/api/v1/admin/articles/${editing.value.id}`, { method: "PATCH", body: payload() })
    else await request("/api/v1/admin/articles", { method: "POST", body: payload() })
    dialogOpen.value = false
    await load("/api/v1/admin/articles")
  }, editing.value ? "admin.updated" : "admin.created")
}
async function unpublish(row: any) {
  await run(async () => {
    await request(`/api/v1/admin/articles/${row.id}`, {
      method: "PATCH",
      body: {
        slug: row.slug,
        title_json: row.title_i18n,
        excerpt_json: row.excerpt_i18n || {},
        body_json: row.body_i18n || { fa: "", en: "", ar: "", tr: "" },
        cover_image: row.cover_image,
        category_id: row.category_id,
        is_published: false,
      },
    })
    await load("/api/v1/admin/articles")
  }, "admin.updated")
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.articles') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" :create-label="t('actions.create')" @create="openCreate" />
    <article v-for="row in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="row.id" class="card mt-3 p-4">
      <p>{{ row.slug }} · {{ loc(row.title_i18n) }} · {{ row.is_published ? t('admin.published') : t('status.unpublished') }}</p>
      <div class="mt-3 flex flex-wrap gap-2">
        <button class="btn btn-ghost" @click="openEdit(row)">{{ t('actions.edit') }}</button>
        <button v-if="row.is_published" class="btn btn-ghost" @click="unpublish(row)">{{ t('actions.unpublish') }}</button>
      </div>
    </article>
    <AdminDialog :open="dialogOpen" :title="editing ? t('actions.edit') : t('actions.create')" @close="dialogOpen = false">
      <form class="space-y-3" @submit.prevent="save">
        <input v-model="form.slug" required class="field" :placeholder="t('admin.slug')" />
        <AdminLocaleFields v-model="form.title_json" required />
        <AdminLocaleFields v-model="form.excerpt_json" />
        <AdminLocaleFields v-model="form.body_json" multiline required />
        <input v-model="form.cover_image" class="field" :placeholder="t('admin.cover')" />
        <AppSelect
          v-model="form.category_id"
          :placeholder="t('admin.category')"
          :options="[{ value: '', label: t('admin.category') }, ...cats.map((c) => ({ value: String(c.id), label: loc(c.title_i18n) }))]"
        />
        <label class="flex items-center gap-2 text-sm"><input v-model="form.is_published" type="checkbox" /> {{ t('admin.published') }}</label>
        <button class="btn btn-primary">{{ t('actions.save') }}</button>
      </form>
    </AdminDialog>
  </div>
</template>
