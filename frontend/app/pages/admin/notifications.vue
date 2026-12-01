<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { formatDateTime } = useFormatDate()
const { rows, loading, q, page, paged, totalPages, load, run, request } = useAdminPage<any>()
onMounted(() => load("/api/v1/admin/notifications"))

function noteText(row: any) {
  const params = row.data || {}
  const titleKey = `notify.${row.type}.title`
  const bodyKey = `notify.${row.type}.body`
  const title = t(titleKey, params)
  const body = t(bodyKey, params)
  return {
    title: title === titleKey ? row.title : title,
    body: body === bodyKey ? row.body : body,
  }
}

async function mark(id: string) {
  await run(async () => {
    await request(`/api/v1/admin/notifications/${id}/read`, { method: "POST" })
    await load("/api/v1/admin/notifications")
  }, "admin.updated")
}
async function markAll() {
  await run(async () => {
    await request("/api/v1/admin/notifications/read-all", { method: "POST" })
    await load("/api/v1/admin/notifications")
  }, "admin.updated")
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.notifications') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <button class="btn btn-ghost mt-3" @click="markAll">{{ t('admin.markAllRead') }}</button>
    <p v-if="!loading && !paged.length" class="mt-6 text-sm text-[var(--muted)]">{{ t('empty.default') }}</p>
    <ul class="mt-6 space-y-2">
      <li v-for="row in paged" :key="row.id" class="card p-4 text-sm">
        <p class="font-medium">{{ noteText(row).title }}</p>
        <p class="text-[var(--muted)]">{{ noteText(row).body }}</p>
        <p class="mt-1 text-xs">{{ row.is_read ? t('admin.read') : t('admin.unread') }} · {{ formatDateTime(row.created_at) }}</p>
        <button v-if="!row.is_read" class="btn btn-ghost mt-2 !py-1 text-xs" @click="mark(row.id)">{{ t('actions.markRead') }}</button>
      </li>
    </ul>
    <AdminPager v-model="page" :total-pages="totalPages" />
  </div>
</template>
