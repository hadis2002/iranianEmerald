<script setup lang="ts">
const { t } = useI18n()
const { request } = useApi()
const quotes = ref<any[]>([])
const message = ref("")

onMounted(async () => {
  message.value = t("quotes.revisionDefault")
  const token = import.meta.client ? localStorage.getItem("ex-token") : null
  quotes.value = await request("/api/v1/export/quotes", { query: token ? { token } : {} }).catch(() => [])
})

async function act(id: string, path: string) {
  const token = localStorage.getItem("ex-token")
  const data: any = await request(`/api/v1/export/quotes/${id}/${path}${token ? `?token=${token}` : ""}`, {
    method: "POST",
    body: path === "revision" ? { message: message.value } : {},
  })
  if (data.order) navigateTo(useLocalePath()(`/orders/confirmation?order=${data.order.order_number}&token=${data.order.tracking_token}`))
  else quotes.value = quotes.value.map((q) => (q.id === id ? data : q))
}
</script>

<template>
  <div class="container-page py-16">
    <h1 class="font-display text-4xl">{{ t('export.quotes') }}</h1>
    <p v-if="!quotes.length" class="mt-8">{{ t('empty.default') }}</p>
    <article v-for="quote in quotes" :key="quote.id" class="card mt-6 p-6 space-y-3">
      <p>{{ quote.quote_number }} · {{ t(`status.${quote.status}`) }}</p>
      <p>{{ quote.current?.total }} {{ quote.currency }}</p>
      <textarea v-model="message" class="field" :placeholder="t('quotes.revisionHint')" />
      <p>{{ t('orders.quotedReady') }}</p>
      <p>{{ t('orders.finalizeAsk') }}</p>
      <div class="flex flex-wrap gap-2">
        <button class="btn btn-primary" @click="act(quote.id, 'accept')">{{ t('orders.finalizeYes') }}</button>
        <button class="btn btn-ghost" @click="act(quote.id, 'decline')">{{ t('orders.finalizeNo') }}</button>
      </div>
    </article>
  </div>
</template>
