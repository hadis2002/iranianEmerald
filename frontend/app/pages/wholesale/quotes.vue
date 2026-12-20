<script setup lang="ts">
const { t } = useI18n()
const { request } = useApi()
const quotes = ref<any[]>([])
const accepted = reactive<Record<string, number | null>>({})
const { show } = useToast()
const message = ref("")

onMounted(async () => {
  message.value = t("quotes.revisionDefault")
  quotes.value = await request<any[]>("/api/v1/wholesale/quotes").catch(() => [])
})

async function act(id: string, path: string) {
  if (path === "accept" && accepted[id] == null) { show(t("commerce.agreed"),"err"); return }
  const version = quotes.value.find(q => q.id === id)?.current_version
  const data: any = await request(`/api/v1/wholesale/quotes/${id}/${path}`, {
    query: { version:String(version), ...(path === "accept" ? {terms_version:String(accepted[id])} : {}) },
    method: "POST",
    body: path === "revision" ? { message: message.value } : {},
  })
  if (data.order) navigateTo(useLocalePath()(`/orders/${data.order.id}`))
  else quotes.value = quotes.value.map((q) => (q.id === id ? data : q))
}
</script>

<template>
  <div class="container-page py-16">
    <h1 class="font-display text-4xl">{{ t('wholesale.quotes') }}</h1>
    <p v-if="!quotes.length" class="mt-8">{{ t('empty.default') }}</p>
    <article v-for="quote in quotes" :key="quote.id" class="card mt-6 p-6 space-y-3">
      <p class="font-medium">{{ quote.quote_number }} · {{ t(`status.${quote.status}`) }} · v{{ quote.current_version }}</p>
      <p>{{ quote.current?.total }} {{ quote.currency }}</p>
      <textarea v-model="message" class="field" :placeholder="t('quotes.revisionHint')" />
      <div v-if="['sent','viewed'].includes(quote.status)" class="flex flex-wrap gap-2">
        <TermsConsent v-model="accepted[quote.id]" />
        <button class="btn btn-primary" @click="act(quote.id, 'accept')">{{ t('actions.accept') }}</button>
        <button class="btn btn-ghost" @click="act(quote.id, 'revision')">{{ t('actions.revision') }}</button>
      </div>
    </article>
  </div>
</template>
