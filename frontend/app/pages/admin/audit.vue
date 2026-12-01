<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { formatDateTime } = useFormatDate()
const { rows, loading, q, page, paged, totalPages, load } = useAdminPage<any>()
onMounted(() => load("/api/v1/admin/audit-logs"))
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.audit') }}</h1>
    <p class="mt-2 text-sm text-[var(--muted)]">{{ t('admin.auditImmutable') }}</p>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <p v-if="!loading && !paged.length" class="mt-6 text-sm text-[var(--muted)]">{{ t('admin.empty') }}</p>
    <ul class="mt-6 space-y-2">
      <li v-for="a in paged" :key="a.id" class="card p-4 text-sm">{{ a.action }} · {{ a.entity_type }} · {{ formatDateTime(a.created_at) }}</li>
    </ul>
    <AdminPager v-model="page" :total-pages="totalPages" />
  </div>
</template>
