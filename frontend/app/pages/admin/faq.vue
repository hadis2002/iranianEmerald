<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const loc = useLocLabel()
const admin = useAdminPage<any>()
const { rows, loading, q, load, run, request, state, openDialog, closeDialog } = admin
const editing = ref<any>(null)
const showDialog = ref(false)
const form = reactive({
  category: "general",
  question_json: emptyI18n(),
  answer_json: emptyI18n(),
  keywords: "",
  sort_order: 0,
  is_active: true,
})
onMounted(() => {
  load("/api/v1/admin/faq")
  if (!import.meta.client) return
  document.addEventListener("click", (event) => {
    const target = event.target as HTMLElement | null
    if (target?.closest("[data-testid=admin-create]")) showDialog.value = true
  })
})

function openCreate() {
  editing.value = null
  Object.assign(form, { category: "general", question_json: emptyI18n(), answer_json: emptyI18n(), keywords: "", sort_order: 0, is_active: true })
  showDialog.value = true
  state.dialogOpen = true
  openDialog()
}
function openEdit(row: any) {
  showDialog.value = true
  editing.value = row
  Object.assign(form, {
    category: row.category,
    question_json: ensureI18n(row.question_i18n),
    answer_json: ensureI18n(row.answer_i18n),
    keywords: (row.keywords || []).join(", "),
    sort_order: row.sort_order || 0,
    is_active: row.is_active,
  })
  openDialog()
}
function payload() {
  return {
    category: form.category,
    question_json: form.question_json,
    answer_json: form.answer_json,
    keywords: form.keywords.split(",").map((s) => s.trim()).filter(Boolean),
    sort_order: form.sort_order,
    is_active: form.is_active,
  }
}
async function save() {
  await run(async () => {
    if (editing.value) {
      await request(`/api/v1/admin/faq/${editing.value.id}`, { method: "PATCH", body: payload() })
    } else {
      await request("/api/v1/admin/faq", { method: "POST", body: payload() })
    }
    state.dialogOpen = false
    showDialog.value = false
    await load("/api/v1/admin/faq")
  }, editing.value ? "admin.updated" : "admin.created")
}
async function deactivate(row: any) {
  await run(async () => {
    await request(`/api/v1/admin/faq/${row.id}`, {
      method: "PATCH",
      body: {
        category: row.category,
        question_json: row.question_i18n,
        answer_json: row.answer_i18n,
        keywords: row.keywords || [],
        sort_order: row.sort_order || 0,
        is_active: false,
      },
    })
    await load("/api/v1/admin/faq")
  }, "admin.deactivated")
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.faq') }}</h1>
    <div class="mt-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <input v-model="q" class="field max-w-md" :placeholder="t('admin.search')" />
      <button type="button" class="btn btn-primary" data-testid="admin-create" @click="showDialog = true">{{ t('actions.create') }}</button>
    </div>
    <article v-for="row in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="row.id" class="card mt-3 p-4">
      <p>{{ loc(row.question_i18n) }}</p>
      <p class="mt-1 text-xs text-[var(--muted)]">{{ row.category }} · {{ row.is_active ? t('status.active') : t('status.inactive') }}</p>
      <div class="mt-3 flex flex-wrap gap-2">
        <button class="btn btn-ghost" @click="openEdit(row)">{{ t('actions.edit') }}</button>
        <button v-if="row.is_active" class="btn btn-ghost" @click="deactivate(row)">{{ t('actions.deactivate') }}</button>
      </div>
    </article>
    <div v-if="showDialog" class="admin-overlay" @click.self="showDialog = false">
      <article class="card max-h-[90svh] w-full max-w-2xl overflow-y-auto p-6" role="dialog" aria-modal="true" data-testid="admin-dialog">
        <div class="flex items-start justify-between gap-3">
          <h2 class="font-display text-2xl">{{ editing ? t('actions.edit') : t('actions.create') }}</h2>
          <button type="button" class="btn btn-ghost !px-3 !py-1" @click="showDialog = false">{{ t('actions.close') }}</button>
        </div>
        <form class="mt-5 space-y-3" @submit.prevent="save">
          <input v-model="form.category" class="field" :placeholder="t('admin.category')" />
          <p class="text-xs text-[var(--muted)]">{{ t('admin.question') }}</p>
          <AdminLocaleFields v-model="form.question_json" required />
          <p class="text-xs text-[var(--muted)]">{{ t('admin.answer') }}</p>
          <AdminLocaleFields v-model="form.answer_json" multiline required />
          <input v-model="form.keywords" class="field" :placeholder="t('admin.keywords')" />
          <label class="flex items-center gap-2 text-sm"><input v-model="form.is_active" type="checkbox" /> {{ t('admin.isActive') }}</label>
          <button class="btn btn-primary">{{ t('actions.save') }}</button>
        </form>
      </article>
    </div>
  </div>
</template>
