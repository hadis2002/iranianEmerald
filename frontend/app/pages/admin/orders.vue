<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { formatDateTime } = useFormatDate()
const { request } = useApi()
const { show } = useToast()
const alerts = useAlert()
const rows = ref<any[]>([])
const visible = computed(() => rows.value.slice(0,12))
const loading = ref(false)
const q = ref("")
const page = ref(1)
const selected = ref<any>()
const oldest = ref(false)
const statusFilter = ref(String(useRoute().query.status || ''))
const statuses = ["pending_confirmation", "awaiting_contract", "payment_failed", "confirmed", "preparing", "ready_to_ship", "shipped", "delivered", "cancelled", "refunded"]
if(!statuses.includes(statusFilter.value)) statusFilter.value=''
const shipment = ref<Record<string,string | boolean>>({})
let revision = 0
watch([q, statusFilter, oldest], () => page.value = 1)
watch([page,q,statusFilter,oldest], (_, __, cleanup) => {
  if (import.meta.server) return
  const serial = ++revision
  loading.value = true
  const timer = setTimeout(async () => {
    try {
      const result = await request<any[]>("/api/v1/admin/orders", { query: {
        oldest:String(oldest.value), limit:"13", offset:String((page.value-1)*12), status:statusFilter.value, q:q.value.trim(),
      }})
      if (serial === revision) rows.value = result
    } catch { show(t("errors.offline"),"err") }
    finally { if (serial === revision) loading.value = false }
  }, 250)
  cleanup(() => clearTimeout(timer))
}, { immediate:true })
function update(order: any) {
  selected.value = order
  rows.value = rows.value.map(r => r.id === order.id ? order : r)
}
async function setStatus(status: string) {
  if (!await alerts.confirm(t("admin.confirmStatus"))) return
  try {
    update(await request("/api/v1/admin/orders/" + selected.value.id + "/status", {
      method:"POST", body:{ status, ...(status === "shipped" ? shipment.value : {}) },
    }))
    show(t("admin.updated"), "ok")
  } catch { show(t("trade.failed"),"err") }
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.orders') }}</h1>
    <AdminReportExport :status="statusFilter" :q="q" />
    <p class="mt-2 text-sm text-[var(--muted)]">{{ t('admin.ordersNoDelete') }}</p>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <div class="mt-3 flex flex-col gap-3 sm:flex-row">
      <label><input type="checkbox" v-model="oldest" /> {{ t("commerce.oldest") }}</label>
      <AppSelect
        v-model="statusFilter"
        class="max-w-xs"
        :options="[{ value: '', label: t('orders.status') }, ...statuses.map((s) => ({ value: s, label: t(`status.${s}`) }))]"
      />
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
              <button class="btn btn-ghost" @click="selected = order; shipment = {}">{{ t('admin.updateStatus') }}</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <div class="mt-4 flex gap-4">
      <button class="btn btn-ghost" :disabled="page === 1 || loading" @click="page--">{{ t("actions.previous") }}</button>
      <button class="btn btn-ghost" :disabled="rows.length < 13 || loading" @click="page++">{{ t("actions.next") }}</button>
    </div>
    <AdminDialog :open="!!selected" :title="selected?.order_number || ''" @close="selected = null">
      <div v-if="selected" class="grid gap-3">
        <p>{{ selected.address?.full_name }} · {{ selected.address?.country }} / {{ selected.address?.city }} · {{ selected.address?.line1 }}</p>
        <p v-for="line in selected.items" :key="line.id">{{ line.snapshot?.packaging_code }} · {{ line.quantity }} × {{ line.weight_g }} {{ t("product.g") }}</p>
        <p>{{ selected.customer?.name || selected.customer?.first_name }} {{ selected.customer?.last_name }} · {{ selected.customer?.phone }} · {{ selected.customer?.email }}</p>
        <dl class="grid grid-cols-2 gap-2">
          <dt>{{ t('trade.subtotal') }}</dt><dd>{{ selected.subtotal }} {{ selected.currency }}</dd>
          <dt>{{ t('trade.shipping') }}</dt><dd>{{ selected.shipping_cost }} {{ selected.currency }}</dd>
          <dt>{{ t('trade.additional_costs') }}</dt><dd>{{ selected.trade.additional_costs || 0 }} {{ selected.currency }}</dd>
        </dl>
        <SettlementPanel :key="selected.id" :order="selected" admin @update="update" />
        <template v-if="selected.status === 'ready_to_ship'">
          <label v-for="key in ['tracking_number','batch','produced_on','expires_on']" :key="key">
            {{ t('trade.'+key) }}<input v-model="shipment[key]" class="field" :name="key" :type="key.endsWith('_on') ? 'date' : 'text'" />
          </label>
          <label v-for="key in ['carrier','waybill','delivery_date','handling']" :key="key">{{ t('workflow.'+key) }}
            <input class="field" :name="key" v-model="shipment[key]" :type="key==='delivery_date'?'date':'text'"/>
          </label>
          <label v-if="selected.currency === 'USD'"><input name="clearance_checked" v-model="shipment.clearance_checked" type="checkbox" /> {{ t("trade.clearance") }}</label>
        </template>
        <button v-for="status in selected.next_statuses" :key="status" class="btn btn-primary" @click="setStatus(status)">{{ t('status.' + status) }}</button>
      </div>
    </AdminDialog>
  </div>
</template>
