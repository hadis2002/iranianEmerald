<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { rows, loading, q, load, run, request, dialogOpen } = useAdminPage<any>()
const editing = ref<any>(null)
const kicker = ref(emptyI18n())
const title = ref(emptyI18n())
const subtitle = ref(emptyI18n())
const images = ref("")
const visible = ref(true)

onMounted(() => load("/api/v1/admin/homepage"))

function openEdit(row: any) {
  editing.value = row
  const content = row.content || {}
  kicker.value = ensureI18n(content.kicker)
  title.value = ensureI18n(content.title)
  subtitle.value = ensureI18n(content.subtitle)
  images.value = (row.images || []).join(", ")
  visible.value = row.is_visible
  dialogOpen.value = true
}

async function save() {
  if (!editing.value) return
  await run(async () => {
    await request(`/api/v1/admin/homepage/${editing.value.key}`, {
      method: "PATCH",
      body: {
        content_json: { kicker: kicker.value, title: title.value, subtitle: subtitle.value },
        images_json: images.value.split(",").map((s) => s.trim()).filter(Boolean),
        is_visible: visible.value,
      },
    })
    dialogOpen.value = false
    await load("/api/v1/admin/homepage")
  })
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.homepage') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <article v-for="row in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="row.id" class="card mt-3 flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
      <span>{{ row.key }} · {{ row.is_visible ? t('admin.visible') : t('status.inactive') }}</span>
      <button class="btn btn-ghost" @click="openEdit(row)">{{ t('actions.edit') }}</button>
    </article>
    <AdminDialog :open="dialogOpen" :title="t('admin.section')" @close="dialogOpen = false">
      <form class="space-y-3" @submit.prevent="save">
        <p class="text-xs text-[var(--muted)]">{{ t('hero.kicker') }}</p>
        <AdminLocaleFields v-model="kicker" />
        <p class="text-xs text-[var(--muted)]">{{ t('admin.title') }}</p>
        <AdminLocaleFields v-model="title" />
        <p class="text-xs text-[var(--muted)]">{{ t('hero.subtitle') }}</p>
        <AdminLocaleFields v-model="subtitle" multiline />
        <input v-model="images" class="field" :placeholder="t('admin.images')" />
        <label class="flex items-center gap-2 text-sm"><input v-model="visible" type="checkbox" /> {{ t('admin.visible') }}</label>
        <button class="btn btn-primary">{{ t('actions.save') }}</button>
      </form>
    </AdminDialog>
  </div>
</template>
