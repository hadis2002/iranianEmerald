<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { rows, loading, q, page, paged, totalPages, load, run, askConfirm, acceptConfirm, confirm, request } = useAdminPage<any>()
onMounted(() => load("/api/v1/admin/customers"))

async function toggle(user: any) {
  askConfirm(t("admin.confirmDeactivate"), user.email, async () => {
    await run(async () => {
      await request(`/api/v1/admin/users/${user.id}`, { method: "PATCH", body: { is_active: !user.is_active } })
      await load("/api/v1/admin/customers")
    }, "admin.updated")
  })
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.customers') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <p v-if="!loading && !paged.length" class="mt-6 text-sm text-[var(--muted)]">{{ t('admin.empty') }}</p>
    <ul class="mt-6 space-y-2">
      <li v-for="c in paged" :key="c.id" class="card flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p>{{ c.email }} · {{ c.first_name }} {{ c.last_name }}</p>
          <p class="text-xs text-[var(--muted)]">{{ c.is_active ? t('status.active') : t('status.inactive') }}</p>
        </div>
        <button class="btn btn-ghost shrink-0" @click="toggle(c)">{{ c.is_active ? t('actions.deactivate') : t('actions.activate') }}</button>
      </li>
    </ul>
    <AdminPager v-model="page" :total-pages="totalPages" />
    <AdminConfirm :open="confirm.open" :title="confirm.title" :body="confirm.body" @cancel="confirm.open = false" @confirm="acceptConfirm()" />
  </div>
</template>
