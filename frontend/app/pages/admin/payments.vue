<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { formatDateTime } = useFormatDate()
const { rows, loading, q, page, paged, totalPages, load, run, request } = useAdminPage<any>("/api/v1/admin/payments")
function statusLabel(status: string) {
  const key = `status.${status}`
  const translated = t(key)
  return translated === key ? status : translated
}
const selected = ref<any>()
async function review(row: any) {
  selected.value = await request("/api/v1/orders/" + row.order_id)
}
function update(order: any) {
  selected.value = order
  for (const payment of order.payments) {
    const row = rows.value.find(r => r.id === payment.id)
    if (row) row.status = payment.status
  }
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.payments') }}</h1>
    <p class="mt-2 text-sm text-[var(--muted)]">{{ t('admin.paymentsImmutable') }}</p>
    <AdminDialog :open="!!selected" :title="selected?.order_number || ''" @close="selected = null">
      <SettlementPanel v-if="selected" :order="selected" admin @update="update" />
    </AdminDialog>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <p v-if="!loading && !paged.length" class="mt-6 text-sm text-[var(--muted)]">{{ t('admin.empty') }}</p>
    <div class="mt-6 table-scroll">
      <table class="w-full text-sm">
        <thead>
          <tr class="text-start">
            <th class="p-2">{{ t('orders.status') }}</th>
            <th>{{ t('cart.total') }}</th>
            <th>{{ t('admin.cardToCard') }}</th>
            <th>{{ t('admin.createdAt') }}</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in paged" :key="row.id" class="border-t" style="border-color: var(--line)">
            <td class="p-2">{{ statusLabel(row.status) }}</td>
            <td>{{ row.amount }} {{ row.currency }}</td>
            <td>{{ row.ref_number || row.track_id }}</td>
            <td class="p-2 text-[var(--muted)]">{{ formatDateTime(row.created_at) }}</td>
            <td class="p-2">
              <div v-if="row.status === 'receipt_submitted'" class="flex flex-wrap gap-2">
                <button class="btn btn-ghost" @click="review(row)">{{ t('admin.updateStatus') }}</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <AdminPager v-model="page" :total-pages="totalPages" />
  </div>
</template>
