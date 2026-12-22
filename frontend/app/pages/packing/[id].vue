<script setup lang="ts">
definePageMeta({ layout: false })
const { t } = useI18n()
const route = useRoute()
const { request } = useApi()
const packing = ref<Record<string, string | number>>()
const failed = ref(false)
const { template: letterhead, loadTemplate } = useDocumentTemplate()
onMounted(async () => {
  try {
    const order = await request<any>("/api/v1/orders/" + route.params.id)
    await loadTemplate(order.trade?.consent?.version, "packing")
    packing.value = order.trade?.packing
    failed.value = !packing.value
  } catch { failed.value = true }
})
function printList() { window.print() }
</script>

<template>
  <section class="sales-paper mx-auto max-w-3xl p-6">
    <p v-if="failed" role="alert">{{ t("errors.notFound") }}</p>
    <article v-if="packing">
      <header class="flex flex-wrap justify-between gap-4 mb-8 items-center">
        <img src="/brand-mark.svg" width="72" alt="" />
        <h1 class="font-display text-3xl">{{ t("packing.title") }}</h1>
        <button class="btn btn-primary print:hidden" @click="printList">{{ t("trade.print") }}</button>
      </header>
      <p v-if="letterhead?.heading" dir="auto" class="font-semibold my-2 break-words">{{ letterhead.heading }}</p>
      <dl>
        <div v-for="(value,key) in packing" :key="key" class="grid grid-cols-2 border-b py-3 gap-3">
          <dt class="font-semibold">{{ t('packing.' + key) }}</dt>
          <dd class="whitespace-pre-wrap break-words"><bdi>{{ value }}</bdi></dd>
        </div>
      </dl>
      <footer v-if="letterhead?.footer" dir="auto" class="whitespace-pre-wrap break-words mt-5 border-t pt-3">{{ letterhead.footer }}</footer>
    </article>
  </section>
</template>

