<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { request } = useApi()
const { show } = useToast()
const requests = ref<any[]>([])
const quotes = ref<any[]>([])
const loading = ref(true)
const q = ref("")
const form = reactive({ unit_price: "1800000", currency: "IRR", shipping: "250000", discount: "0", notes: "", status: "under_review" })
const selected = ref<any>(null)

onMounted(load)
async function load() {
  loading.value = true
  try {
    requests.value = await request("/api/v1/admin/wholesale/requests")
    quotes.value = await request("/api/v1/admin/wholesale/quotes")
  } catch (err: any) {
    show(err.message || t("errors.generic"), "err")
  } finally {
    loading.value = false
  }
}
async function quote(id: string) {
  await request(`/api/v1/admin/wholesale/requests/${id}/quotes`, { method: "POST", body: { unit_price: form.unit_price, currency: form.currency, shipping: form.shipping, discount: form.discount, notes: form.notes } })
  show(t("admin.created"), "ok")
  await load()
}
async function setStatus(id: string) {
  await request(`/api/v1/admin/wholesale/requests/${id}/status`, { method: "POST", body: { status: form.status, admin_notes: form.notes } })
  show(t("admin.updated"), "ok")
  await load()
}
const reqs = computed(() => requests.value.filter((r) => JSON.stringify(r).toLowerCase().includes(q.value.toLowerCase())))
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.wholesale') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <form class="card mt-4 grid gap-3 p-5 md:grid-cols-4">
      <input v-model="form.unit_price" class="field" :placeholder="t('admin.unitPrice')" />
      <input v-model="form.shipping" class="field" :placeholder="t('admin.shippingCost')" />
      <input v-model="form.discount" class="field" :placeholder="t('admin.discount')" />
      <AppSelect
        v-model="form.status"
        :options="[
          { value: 'under_review', label: t('status.under_review') },
          { value: 'info_requested', label: t('status.info_requested') },
          { value: 'quoted', label: t('status.quoted') },
          { value: 'rejected', label: t('status.rejected') },
          { value: 'cancelled', label: t('status.cancelled') },
        ]"
      />
      <input v-model="form.notes" class="field md:col-span-4" :placeholder="t('admin.notes')" />
    </form>
    <article v-for="row in reqs" :key="row.id" class="card mt-3 p-4">
      <div class="flex flex-col gap-3 lg:flex-row lg:items-start lg:justify-between">
        <div class="min-w-0 text-sm">
          <p class="font-medium">{{ row.request_number }} · {{ row.company }} · {{ t(`status.${row.status}`, row.status) }}</p>
          <p>{{ row.email }} · {{ row.city }} / {{ row.province }} / {{ row.country }}</p>
          <p v-if="row.order_basis === 'quantity'">{{ t('product.quantityLabel') }}: {{ row.quantity }}</p>
          <p v-else>{{ t('orders.weightLabel') }}: {{ row.weight_kg }} {{ t('product.kg') }}</p>
          <p v-if="row.address_line">{{ row.address_line }}</p>
          <p v-if="row.admin_notes" class="text-[var(--muted)]">{{ row.admin_notes }}</p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button class="btn btn-ghost" @click="setStatus(row.id)">{{ t('admin.updateStatus') }}</button>
          <button v-if="!['converted','invoiced','accepted'].includes(row.status)" class="btn btn-primary" @click="quote(row.id)">{{ t('admin.createQuotation') }}</button>
          <span v-else class="text-xs text-[var(--muted)]">{{ t('admin.invoiceIssued') }}</span>
        </div>
      </div>
    </article>
    <h2 class="mt-8 font-medium">{{ t('wholesale.quotes') }}</h2>
    <article v-for="row in quotes" :key="row.id" class="card mt-3 p-4 text-sm">
      {{ row.quote_number }} v{{ row.current_version }} · {{ t(`status.${row.status}`) }} · {{ row.current?.total }} {{ row.currency }}
    </article>
  </div>
</template>
