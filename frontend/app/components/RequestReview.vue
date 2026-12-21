<script setup lang="ts">
const props = defineProps<{ kind: "wholesale" | "export" }>()
const { t } = useI18n()
const base = "/api/v1/admin/" + props.kind + "/requests"
const { request, show, q, page, totalPages, paged: visible, loading } = useAdminPage(base)
const selected = ref<any>()
const busy = ref(false)
const contract = computed(() => selected.value?.currency === "USD" && selected.value.kind !== "retail")
const fresh = () => ({ unit_price: "", shipping: "", additional_costs: "0", packaging_cost: "0", notes: "", reviewed: false, incoterm: "", transport_mode: "road", named_place: "", terms: "", valid_days: 14 })
const form = ref(fresh())
const status = ref("under_review")
const error = ref("")
function open(row: any) {
  form.value = fresh()
  status.value = "under_review"
  selected.value = row
  error.value = ""
}
async function submit(quote: boolean) {
  if (busy.value) return
  busy.value = true
  const row = selected.value
  const { incoterm, transport_mode, named_place, terms, ...costs } = form.value
  try {
    const body = quote ? { ...costs, currency: row.currency, ...(contract.value ? { incoterm, transport_mode, named_place, terms } : {}) }
      : { status: status.value, admin_notes: costs.notes }
    const result = await request<any>(base + "/" + row.id + (quote ? "/proforma" : "/status"), { method:"POST", body })
    row.status = quote ? "awaiting_customer" : result.status
    row.document = result.id
    selected.value = null
    show(t("admin.updated"), "ok")
  } catch { error.value = t("errors.validation") }
  finally { busy.value = false }
}
</script>
<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.' + kind) }}</h1>
    <AdminToolbar v-model:q="q" :loading="busy || loading" />
    <article v-for="row in visible" :key="row.id" class="card mt-4 flex flex-wrap items-center justify-between gap-4 p-5">
      <div>
        <strong>{{ row.request_number }} · {{ row.name }}</strong>
        <p>{{ t('orders.kind.' + row.kind) }} · {{ row.country }} / {{ row.city }} · {{ row.currency }}</p>
        <p>{{ row.quantity }} × {{ row.weight_kg }} {{ t('product.kg') }} · {{ t('status.' + row.status, row.status) }}</p>
      </div>
      <button class="btn btn-ghost" @click="open(row)">{{ t('admin.updateStatus') }}</button>
      <NuxtLinkLocale v-if="row.kind !== 'retail'" :to="`/negotiations/${kind}/${row.id}`" class="btn btn-ghost">{{ t('neg.room') }}</NuxtLinkLocale>
    </article>
    <AdminPager v-model="page" :total-pages="totalPages" />
    <AdminDialog :open="!!selected" :title="selected?.request_number || ''" @close="selected = null">
      <form v-if="selected" class="grid gap-4 sm:grid-cols-2" @submit.prevent="submit(true)">
        <p class="sm:col-span-2">{{ selected.company }} · {{ selected.phone }} · {{ selected.email }}<br>{{ selected.country }} / {{ selected.city }} · {{ selected.address_line }}<br>{{ selected.notes }}</p>
        <p v-if="selected.business?.activity" class="sm:col-span-2">{{ t('commerce.'+selected.business.entity) }} · {{ t('commerce.'+selected.business.activity) }} · {{ selected.business.description }}</p>
        <template v-if="['submitted','under_review','info_requested','awaiting_customer','quoted'].includes(selected.status)">
          <label class="sm:col-span-2">{{ t('admin.notes') }}<textarea v-model="form.notes" class="field" /></label>
          <template v-if="selected.status !== 'awaiting_customer'">
            <select class="field" v-model="status"><option v-for="key in ['under_review','info_requested','rejected','cancelled']" :key="key" :value="key">{{ t('status.' + key) }}</option></select>
            <button type="button" class="btn btn-ghost" :disabled="busy" @click="submit(false)">{{ t('admin.updateStatus') }}</button>
          </template>
          <template v-if="selected.status !== 'info_requested'">
            <label v-for="field in (['unit_price','shipping','packaging_cost','additional_costs'] as const)" :key="field">
              {{ t('trade.' + field) }} · {{ selected.currency }}
              <input v-model="form[field]" class="field" :name="field" required type="number" min="0" :step="selected.currency === 'IRR' ? 1 : 0.01" />
            </label>
            <label>{{ t('trade.validity') }}<input v-model="form.valid_days" class="field" required type="number" min="1" max="365" /></label>
            <template v-if="contract">
              <IncotermFields v-model:rule="form.incoterm" v-model:mode="form.transport_mode" />
              <label>{{ t('trade.place') }}<input class="field" name="place" required v-model="form.named_place" /></label>
              <label class="sm:col-span-2">{{ t('trade.terms') }}<textarea class="field" name="terms" required v-model="form.terms" /></label>
            </template>
            <label class="sm:col-span-2"><input v-model="form.reviewed" type="checkbox" required /> {{ t('trade.checked') }}</label>
            <button class="btn btn-primary sm:col-span-2" :disabled="busy">{{ t('admin.createQuotation') }}</button>
          </template>
        </template>
        <p role="alert">{{ error }}</p>
      </form>
    </AdminDialog>
  </div>
</template>
