<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { rows, loading, q, load, run, request } = useAdminPage<any>()
onMounted(() => load("/api/v1/admin/users"))

async function setRole(user: any, role: string) {
  await run(async () => {
    const updated = await request(`/api/v1/admin/users/${user.id}`, { method: "PATCH", body: { role } })
    rows.value = rows.value.map((row) => (row.id === user.id ? { ...row, ...updated } : row))
  }, "admin.updated")
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.roles') }}</h1>
    <p class="mt-3 max-w-2xl text-sm text-[var(--muted)]">{{ t('admin.rolesHint') }}</p>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <ul class="mt-6 space-y-2">
      <li v-for="user in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="user.id" class="card flex flex-wrap items-center justify-between gap-3 p-4">
        <span>{{ user.email }} · {{ t(`admin.role${user.role === 'admin' ? 'Admin' : 'Customer'}`) }} · {{ user.is_active ? t('status.active') : t('status.inactive') }}</span>
        <AppSelect
          class="!w-40"
          size="sm"
          :model-value="user.role"
          :options="[
            { value: 'customer', label: t('admin.roleCustomer') },
            { value: 'admin', label: t('admin.roleAdmin') },
          ]"
          @update:model-value="setRole(user, $event)"
        />
      </li>
    </ul>
  </div>
</template>
