<script setup lang="ts">
definePageMeta({ layout: false })
const { t } = useI18n()
const { request } = useApi()
const route = useRoute()
const { formatMoney } = useFormatMoney()
const { formatDateTime } = useFormatDate()
const doc = ref<any>()
const failed = ref(false)
const pdf=usePdfDownload()
const { template: letterhead, loadTemplate } = useDocumentTemplate()
onMounted(async () => {
  try {
    const invoice = await request<any>("/api/v1/invoices/" + route.params.id)
    await loadTemplate(invoice.details?.template_version, invoice.status === "final" ? "invoice" : "proforma")
    doc.value = invoice
  }
  catch { failed.value = true }
})
function printDocument() { window.print() }
</script>
<template>
  <section class="sheet sales-paper">
    <nav class="flex flex-wrap items-center justify-between gap-3 mb-8"><NuxtLinkLocale to="/orders">{{ t("nav.myOrders") }}</NuxtLinkLocale><div v-if="doc" class="flex flex-wrap gap-2"><button class="btn btn-ghost" :disabled="pdf.busy.value" @click="pdf.download('/api/v1/invoices/'+doc.id+'/pdf',doc.number)">{{ t('pdf.download') }}</button><button class="btn btn-primary" @click="printDocument">{{ t("trade.print") }}</button></div></nav>
    <p v-if="pdf.error.value" role="alert">{{ pdf.error.value }}</p>
    <p v-if="failed">{{ t("errors.notFound") }}</p>
    <article v-else-if="doc">
      <header class="flex flex-wrap items-center justify-between gap-4 pb-6">
        <img src="/brand-mark.svg" width="72" alt="" />
        <div><h1 class="font-display text-3xl">{{ t(doc.status === "final" ? (doc.kind === "export" ? "trade.commercial" : "trade.invoice") : "trade.proforma") }}</h1>
        <strong dir="ltr">{{ doc.number }}</strong> · {{ formatDateTime(doc.created_at) }}</div>
      </header>
      <p v-if="letterhead?.heading" dir="auto" class="font-semibold my-2 break-words">{{ letterhead.heading }}</p>
      <section>{{ typeof doc.details?.seller === "string" && doc.details.seller || t('brand.name') }}<p>{{ doc.details?.order }} {{ doc.details?.proforma }}</p>
        <p v-if="doc.valid_until">{{ t("trade.until") }} {{ formatDateTime(doc.valid_until) }} · {{ t('status.' + doc.status, doc.status) }}</p>
      </section>
      <section>
        <strong>{{ doc.customer.name || [doc.customer.first_name,doc.customer.last_name].join(' ') }} {{ doc.customer.company }}</strong>
        <p>{{ doc.customer.email }} · {{ doc.customer.phone }}</p>
        <p>{{ doc.customer.country || doc.details?.address?.country }} {{ doc.customer.city || doc.details?.address?.city }} {{ doc.customer.address_line || doc.details?.address?.line1 }}</p>
      </section>
      <section v-for="(line,index) in doc.items" :key="index">
        <strong>{{ t("meta.productTitle") }} · {{ t("packaging." + line.packaging_code, line.packaging_code) }}</strong>
        <p>{{ line.quantity }} × {{ line.weight_g || line.weight_kg * 1000 }} {{ t("product.g") }}</p>
        <p>{{ t("trade.unit_price") }} {{ formatMoney(line.unit_price,doc.currency) }} · {{ t("trade.packaging_cost") }} {{ formatMoney(line.packaging_extra || 0,doc.currency) }}</p>
        <p v-if="line.line_total">{{ t('documentCopy.line') }} · <bdi>{{ formatMoney(line.line_total,doc.currency) }}</bdi></p>
      </section>
      <section>
        <p v-for="key in ['subtotal','shipping','additional_costs','total']" :key="key" class="flex justify-between">
          {{ t('trade.' + key) }} <strong dir="ltr">{{ formatMoney(doc[key],doc.currency) }}</strong>
        </p>
      </section>
      <section v-if="doc.details?.incoterm"><strong>Incoterms® 2020 · {{ doc.details.incoterm }} · {{ doc.details.named_place }}</strong><p class="whitespace-pre-wrap">{{ doc.details.terms }}</p></section>
      <section v-if="doc.status === 'final'">{{ t("status.success") }} · {{ t(doc.details?.payment === "crypto" ? "trade.cryptoTransfer" : "checkout.cardToCard") }}<p>{{ t("documentCopy.paymentReference") }} · <bdi>{{ doc.details?.reference }}</bdi></p></section>
      <section v-if="doc.details?.refunds?.length">
        <p v-for="r in doc.details.refunds" :key="r.number">{{ t('trade.refund') }} · {{ r.number }} · {{ r.amount }} {{ doc.currency }} · {{ formatDateTime(r.at) }}</p>
        <strong>{{ t('workflow.net') }} · {{ formatMoney(doc.details.net_paid,doc.currency) }}</strong>
      </section>
      <p class="mt-4">{{ doc.notes }}</p>
      <footer v-if="letterhead?.footer" dir="auto" class="whitespace-pre-wrap break-words mt-5 border-t pt-3">{{ letterhead.footer }}</footer>
    </article>
    <p v-else>{{ t("loading") }}</p>
  </section>
</template>
<style scoped>
.sheet{max-width:48rem;margin:auto;padding:clamp(1rem,5vw,3rem);overflow-wrap:anywhere;line-height:1.9}
header{border-bottom:3px solid var(--accent)}
section{border-bottom:1px solid var(--line);padding-block:1rem}
section:last-of-type{font-weight:600}
</style>
