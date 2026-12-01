<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { formatDateTime } = useFormatDate()
const { rows, loading, q, page, paged, totalPages, load, run, askConfirm, acceptConfirm, confirm, request } = useAdminPage<any>()
const statusFilter = ref("")
const tracking = ref("")
const statuses = ["pending_confirmation", "confirmed", "preparing", "ready_to_ship", "shipped", "delivered", "cancelled"]

onMounted(() => load("/api/v1/admin/orders"))

const visible = computed(() => {
  const list = statusFilter.value ? rows.value.filter((o) => o.status === statusFilter.value && JSON.stringify(o).toLowerCase().includes(q.value.trim().toLowerCase())) : paged.value
  return statusFilter.value ? list.slice((page.value - 1) * 12, page.value * 12) : paged.value
})

async function reviewReceipt(order: any, action: "approve" | "reject") {
  await run(async () => {
    const updated = await request(`/api/v1/admin/orders/${order.id}/receipt/review`, { method: "POST", body: { action } })
    rows.value = rows.value.map((row) => (row.id === order.id ? updated : row))
  }, "admin.updated")
}

async function setStatus(order: any, status: string) {
  askConfirm(t("admin.confirmStatus"), t("admin.ordersNoDelete"), async () => {
    await run(async () => {
      const updated = await request(`/api/v1/admin/orders/${order.id}/status`, {
        method: "POST",
        body: { status, tracking_number: tracking.value || undefined },
      })
      rows.value = rows.value.map((row) => (row.id === order.id ? updated : row))
    })
  })
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.orders') }}</h1>
    <p class="mt-2 text-sm text-[var(--muted)]">{{ t('admin.ordersNoDelete') }}</p>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <div class="mt-3 flex flex-col gap-3 sm:flex-row">
      <AppSelect
        v-model="statusFilter"
        class="max-w-xs"
        :options="[{ value: '', label: t('orders.status') }, ...statuses.map((s) => ({ value: s, label: t(`status.${s}`) }))]"
      />
      <input v-model="tracking" class="field max-w-xs" :placeholder="t('admin.trackingNumber')" />
    </div>
    <p v-if="!loading && !visible.length" class="mt-6 text-sm text-[var(--muted)]">{{ t('admin.empty') }}</p>
    <div class="mt-6 table-scroll">
      <table class="w-full text-sm">
        <thead>
          <tr class="text-start">
            <th class="p-2">{{ t('orders.number') }}</th>
            <th>{{ t('checkout.email') }}</th>
            <th>{{ t('orders.status') }}</th>
            <th>{{ t('cart.total') }}</th>
            <th>{{ t('orders.date') }}</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="order in visible" :key="order.id" class="border-t" style="border-color: var(--line)">
            <td class="p-2">{{ order.order_number }}</td>
            <td class="p-2">{{ order.customer?.email || order.guest_email }}</td>
            <td>{{ t(`status.${order.status}`) }}</td>
            <td>{{ order.total }} {{ order.currency }}</td>
            <td class="p-2 text-[var(--muted)]">{{ formatDateTime(order.created_at) }}</td>
            <td class="p-2">
              <div class="flex flex-col gap-2">
                <div v-if="order.payments?.some((p: any) => p.status === 'receipt_submitted')" class="flex flex-wrap gap-2">
                  <button class="btn btn-primary !py-1 text-xs" @click="reviewReceipt(order, 'approve')">{{ t('admin.approveReceipt') }}</button>
                  <button class="btn btn-ghost !py-1 text-xs" @click="reviewReceipt(order, 'reject')">{{ t('admin.rejectReceipt') }}</button>
                </div>
                <AppSelect
                  size="sm"
                  :model-value="order.status"
                  :options="statuses.map((s) => ({ value: s, label: t(`status.${s}`) }))"
                  @update:model-value="setStatus(order, $event)"
                />
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <AdminPager v-model="page" :total-pages="totalPages" />
    <AdminConfirm :open="confirm.open" :title="confirm.title" :body="confirm.body" @cancel="confirm.open = false" @confirm="acceptConfirm()" />
  </div>
</template>
