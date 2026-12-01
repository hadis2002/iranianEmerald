<script setup lang="ts">
const route = useRoute()
const { request } = useApi()
const { t } = useI18n()
const status = ref("working")

onMounted(async () => {
  await restorePreferredLocale()
  const trackId = String(route.query.trackId || "")
  if (!trackId) {
    status.value = "missing"
    return
  }
  try {
    const order: any = await request(`/api/v1/payments/zibal/mock-complete?trackId=${trackId}&success=true`, { method: "POST" })
    await navigateTo(useLocalePath()(`/orders/confirmation?order=${order.order_number}&token=${order.tracking_token}`))
  } catch {
    status.value = "failed"
  }
})
</script>

<template>
  <div class="container-page py-24 text-center">
    <h1 class="font-display text-4xl">{{ t('loading') }}</h1>
    <p v-if="status === 'failed'" class="mt-4">{{ t('checkout.failed') }}</p>
  </div>
</template>
