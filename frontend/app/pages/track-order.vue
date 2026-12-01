<script setup lang="ts">
const route = useRoute()
const { t } = useI18n()
const { request } = useApi()
const { load, save } = useTracking()
const order_number = ref("")
const tracking_token = ref("")
const order = ref<any>(null)
const error = ref("")
const copiedHint = ref(false)
const hasSaved = ref(false)

onMounted(async () => {
  await restorePreferredLocale()
  const stored = load()
  hasSaved.value = Boolean(stored)
  order_number.value = String(route.query.order || stored?.number || "")
  tracking_token.value = String(route.query.token || stored?.token || "")
  copiedHint.value = Boolean(stored && !route.query.order)
})

function useSaved() {
  const stored = load()
  if (!stored) return
  order_number.value = stored.number
  tracking_token.value = stored.token
}

async function find() {
  error.value = ""
  try {
    order.value = await request("/api/v1/orders/track", {
      method: "POST",
      body: { order_number: order_number.value, tracking_token: tracking_token.value },
    })
    save(order_number.value, tracking_token.value)
  } catch (err: any) {
    order.value = null
    error.value = err.message || t("errors.notFound")
  }
}
</script>

<template>
  <div class="container-page max-w-lg py-16">
    <h1 class="font-display text-4xl">{{ t('orders.guestTitle') }}</h1>
    <p class="mt-3 text-sm text-[var(--muted)]">{{ t('orders.instructions') }}</p>
    <p class="mt-2 text-sm text-[var(--muted)]">{{ t('orders.tokenHint') }}</p>
    <button v-if="hasSaved" type="button" class="btn btn-ghost mt-4" @click="useSaved">{{ t('orders.lastOrder') }}</button>
    <form class="mt-8 space-y-4" @submit.prevent="find">
      <label class="block text-sm">
        {{ t('orders.number') }}
        <input v-model="order_number" required class="field mt-1" :placeholder="t('orders.number')" autocomplete="off" data-testid="track-number" />
      </label>
      <label class="block text-sm">
        {{ t('orders.token') }}
        <input v-model="tracking_token" required class="field mt-1" :placeholder="t('orders.token')" autocomplete="off" data-testid="track-token" />
      </label>
      <button class="btn btn-primary w-full" data-testid="find-order">{{ t('orders.find') }}</button>
    </form>
    <p v-if="error" class="mt-4 text-sm text-rose-700">{{ error }}</p>
    <div v-if="order" class="card mt-8 p-6 space-y-2" data-testid="tracked-order">
      <p class="font-medium">{{ order.order_number }}</p>
      <p>{{ t(`status.${order.status}`) }}</p>
      <p>{{ order.total }} {{ order.currency }}</p>
    </div>
  </div>
</template>
