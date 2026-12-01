<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { rows, loading, q, page, paged, totalPages, load, run, askConfirm, acceptConfirm, confirm, request } = useAdminPage<any>()
onMounted(() => load("/api/v1/admin/users"))

async function setActive(user: any, is_active: boolean) {
  askConfirm(t("admin.confirmDeactivate"), user.email, async () => {
    await run(async () => {
      const updated = await request(`/api/v1/admin/users/${user.id}`, { method: "PATCH", body: { is_active } })
      rows.value = rows.value.map((row) => (row.id === user.id ? { ...row, ...updated } : row))
    }, "admin.updated")
  })
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.users') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <ul class="mt-6 space-y-2">
      <li v-for="u in paged" :key="u.id" class="card flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
        <span>{{ u.email }} · {{ t(`admin.role${u.role === 'admin' ? 'Admin' : 'Customer'}`) }} · {{ u.is_active ? t('status.active') : t('status.inactive') }}</span>
        <button class="btn btn-ghost" @click="setActive(u, !u.is_active)">{{ u.is_active ? t('actions.deactivate') : t('actions.activate') }}</button>
      </li>
    </ul>
    <AdminPager v-model="page" :total-pages="totalPages" />
    <AdminConfirm :open="confirm.open" :title="confirm.title" :body="confirm.body" @cancel="confirm.open = false" @confirm="acceptConfirm()" />
  </div>
</template>
