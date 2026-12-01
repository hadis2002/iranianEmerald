<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { rows, loading, q, page, paged, totalPages, load } = useAdminPage<any>()
onMounted(() => load("/api/v1/admin/price-history"))
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.history') }}</h1>
    <p class="mt-2 text-sm text-[var(--muted)]">{{ t('admin.historyImmutable') }}</p>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <p v-if="!loading && !paged.length" class="mt-6 text-sm text-[var(--muted)]">{{ t('admin.empty') }}</p>
    <ul class="mt-6 space-y-2">
      <li v-for="p in paged" :key="p.id" class="card p-4">{{ p.amount }} {{ p.currency }} · {{ p.channel }} · {{ p.note }}</li>
    </ul>
    <AdminPager v-model="page" :total-pages="totalPages" />
  </div>
</template>
