<script setup lang="ts">
definePageMeta({ layout:false })
const { t } = useI18n()
const { request } = useApi()
const route = useRoute()
const contract = ref<any>()
const orderNumber = ref("")
const failed = ref(false)
const { template: letterhead, loadTemplate } = useDocumentTemplate()
const { formatDateTime } = useFormatDate()
onMounted(async () => {
  try {
    const order = await request<any>("/api/v1/orders/" + route.params.id)
    const { trade } = order
    await loadTemplate(trade.consent?.version, "contract")
    orderNumber.value = order.order_number
    contract.value = route.query.version
      ? trade.contract_history?.find((item:any) => item.version === Number(route.query.version)) : trade.contract
    failed.value = !contract.value
  } catch { failed.value = true }
})
function printDocument() { window.print() }
</script>
<template>
  <section class="sales-paper max-w-3xl mx-auto p-6 leading-8 break-words">
    <p v-if="failed" role="alert">{{ t("errors.notFound") }}</p>
    <article v-if="contract" class="space-y-6">
      <header class="flex flex-wrap gap-4 justify-between border-b pb-5">
        <img src="/brand-mark.svg" width="64" alt="" />
        <div><h1 class="font-display text-3xl">{{ t("workflow.contract") }}</h1>
          <bdi>{{ contract.number }}</bdi> · {{ t('commerce.version') }} {{ contract.version }} · {{ t('workflow.' + contract.state) }}</div>
        <button class="btn btn-primary" @click="printDocument">{{ t('trade.print') }}</button>
      </header>
      <p v-if="letterhead?.heading" dir="auto" class="font-semibold my-2 break-words">{{ letterhead.heading }}</p>
      <p>{{ formatDateTime(contract.issued || contract.created) }} · <bdi>{{ contract.proforma }}</bdi> · <bdi>{{ orderNumber }}</bdi></p>
      <section>
        <h2 class="font-bold">{{ t("workflow.parties") }}</h2>
        <p>{{ contract.seller || t('brand.name') }}</p>
        <p>{{ contract.buyer.company }} · {{ contract.buyer.name }} · {{ contract.buyer.email }} · {{ contract.buyer.phone }}</p>
        <p>{{ contract.buyer.country }} {{ contract.buyer.city }} {{ contract.buyer.address_line }}</p>
      </section>
      <section>
        <p>{{ t('workflow.subject') }}</p>
        <p v-for="line in contract.items" :key="line.packaging_code">{{ t("meta.productTitle") }} · {{ t("packaging." + line.packaging_code, line.packaging_code) }} · {{ line.quantity }} × {{ line.weight_g }} {{ t("product.g") }} · {{ t("trade.unit_price") }} {{ line.unit_price }} {{ contract.currency }}</p>
        <p>{{ t('trade.total') }} · {{ contract.total }} {{ contract.currency }} · {{ t('trade.cryptoTransfer') }}</p>
        <p dir="ltr">Incoterms® 2020 · {{ contract.incoterm }} · {{ contract.named_place }}</p>
      </section>
      <p class="whitespace-pre-wrap">{{ contract.terms }}</p>
      <p v-if="contract.accepted">{{ t("documentCopy.accepted") }} · {{ formatDateTime(contract.accepted) }}</p>
      <section class="grid grid-cols-2 gap-6 pt-6">
        <div v-for="role in ['buyer','seller']" :key="role" class="border-t py-5">
          <strong>{{ t("documentCopy."+role) }}</strong>
          <p v-if="contract[role+'_signature']">{{ t("documentCopy.recorded") }} · {{ formatDateTime(contract[role+'_signature'].at) }}</p>
          <div v-else class="mt-10 border-b border-dotted" />
        </div>
      </section>
      <footer v-if="letterhead?.footer" dir="auto" class="whitespace-pre-wrap break-words mt-5 border-t pt-3">{{ letterhead.footer }}</footer>
    </article>
    <p v-else-if="!failed">{{ t("loading") }}</p>
  </section>
</template>
