<script setup lang="ts">
import BankCardPanel from "~/components/checkout/BankCardPanel.vue"

const route = useRoute()
const localePath = useLocalePath()
const { request } = useApi()
const { user, authStatus } = useAuth()
const { t, locale } = useI18n()
const { formatMoney } = useFormatMoney()
const { clearAfterSuccessfulCheckout } = useCart()
const { save, load, copy } = useTracking()
const { messageFor, isAuthError, logDev } = useOrderFetchError()
const order = ref<any>(null)
const loadError = ref("")
const lastFetchError = ref<any>(null)
const loadingOrder = ref(false)
const number = ref("")
const token = ref("")
const copied = ref(false)

const cardPayment = computed(() => {
  const payments = order.value?.payments
  if (!Array.isArray(payments)) return null
  return payments.find((p: any) => p.provider === "card_to_card") || payments[0] || null
})

const hasReceiptOnServer = computed(() => Boolean(cardPayment.value?.has_receipt))

const paymentApproved = computed(() => cardPayment.value?.status === "success")

const awaitingReview = computed(
  () => hasReceiptOnServer.value && !paymentApproved.value && cardPayment.value?.status === "receipt_submitted",
)

const paymentPending = computed(
  () => !hasReceiptOnServer.value && cardPayment.value?.status === "pending" && !paymentApproved.value,
)

const orderClosed = computed(() => ["cancelled", "rejected", "payment_failed"].includes(String(order.value?.status || "")))

const displayNumber = computed(() => number.value || order.value?.order_number || "")

const headTone = computed(() => {
  if (paymentApproved.value) return "ok"
  if (orderClosed.value) return "warn"
  if (paymentPending.value) return "warn"
  if (awaitingReview.value) return "pending"
  return "neutral"
})

const pageTitle = computed(() => {
  if (paymentApproved.value) return t("confirmation.paymentApprovedTitle")
  if (orderClosed.value) return t("confirmation.orderClosedTitle")
  if (paymentPending.value) return t("confirmation.receiptMissingTitle")
  return t("confirmation.titleSuccess")
})

const statusLabel = computed(() => {
  if (paymentApproved.value) return t("confirmation.statusPaymentApproved")
  if (awaitingReview.value) return t("confirmation.statusAwaitingPaymentReview")
  if (paymentPending.value) return t("confirmation.statusReceiptMissing")
  if (orderClosed.value) return t(`status.${order.value?.status}`, String(order.value?.status || ""))
  return t("confirmation.statusAwaitingPaymentReview")
})

const leadMessage = computed(() => {
  if (paymentApproved.value) return t("confirmation.paymentApprovedBody")
  if (awaitingReview.value) return t("confirmation.receiptReceivedBody")
  if (orderClosed.value) return t("confirmation.orderClosedBody")
  if (paymentPending.value) return t("confirmation.receiptMissingBody")
  return ""
})

const firstItem = computed(() => order.value?.items?.[0] ?? null)

const trackHref = computed(() => {
  if (order.value?.id) {
    return localePath(`/orders/${order.value.id}`)
  }
  return localePath("/orders")
})

const loginHref = computed(() =>
  localePath({
    path: "/login",
    query: { redirect: route.fullPath },
  }),
)

async function fetchViaTrack() {
  if (!number.value || !token.value) return null
  return await request("/api/v1/orders/track", {
    method: "POST",
    body: { order_number: number.value, tracking_token: token.value },
  })
}

async function fetchOrder() {
  if (!number.value || authStatus.value === "booting") return
  loadingOrder.value = true
  loadError.value = ""
  lastFetchError.value = null
  try {
    if (user.value) {
      try {
        order.value = await request(`/api/v1/orders/by-number/${encodeURIComponent(number.value)}`)
      } catch (err: any) {
        if (token.value && (err?.code === "forbidden" || err?.status === 403)) {
          order.value = await fetchViaTrack()
        } else {
          throw err
        }
      }
    } else if (token.value) {
      order.value = await fetchViaTrack()
    } else {
      lastFetchError.value = { code: "unauthorized", status: 401 }
      loadError.value = t("orders.sessionExpired")
      return
    }
    if (order.value?.status === "confirmed") {
      clearAfterSuccessfulCheckout("[]")
    }
    const secret = token.value || order.value?.tracking_token || route.query.token
    if (secret) {
      save(number.value, String(secret))
    }
  } catch (err: any) {
    logDev("confirmation", err)
    lastFetchError.value = err
    loadError.value = messageFor(err)
    order.value = null
  } finally {
    loadingOrder.value = false
  }
}

watch(
  [() => authStatus.value, () => user.value, () => number.value],
  ([status, , num]) => {
    if (status === "booting" || !num) return
    if (order.value?.order_number === num) return
    void fetchOrder()
  },
)

onMounted(() => {
  const stored = load()
  number.value = String(route.query.order || stored?.number || "")
  token.value = String(route.query.token || stored?.token || "")
})

async function copyOrderNumber() {
  if (!displayNumber.value) return
  await copy(displayNumber.value)
  copied.value = true
  setTimeout(() => {
    copied.value = false
  }, 2000)
}

function formatWeight(w: number) {
  const locCode = locale.value === "fa" ? "fa-IR" : locale.value
  return `${new Intl.NumberFormat(locCode).format(w)} ${t("product.g")}`
}
</script>

<template>
  <div class="confirmation-page container-page">
    <p v-if="loadingOrder || (authStatus === 'booting' && number)" class="confirmation-page__alert confirmation-page__alert--muted">
      {{ t("loading") }}
    </p>
    <template v-else-if="loadError">
      <p class="confirmation-page__alert" role="alert">{{ loadError }}</p>
      <div class="confirmation-page__error-actions">
        <button type="button" class="btn btn-primary" @click="fetchOrder">{{ t("actions.retry") }}</button>
        <NuxtLinkLocale v-if="isAuthError(lastFetchError)" :to="loginHref" class="btn btn-ghost">{{ t("nav.login") }}</NuxtLinkLocale>
      </div>
    </template>

    <article v-if="order" class="confirmation-page__sheet">
      <header class="confirmation-page__head" :data-tone="headTone">
        <div class="confirmation-page__icon" aria-hidden="true">
          <svg v-if="paymentApproved" class="confirmation-page__icon-svg" viewBox="0 0 48 48" fill="none">
            <circle cx="24" cy="24" r="22" stroke="currentColor" stroke-width="1.5" opacity="0.35" />
            <path
              d="M15 24.5l6.2 6.2L33 18.5"
              stroke="currentColor"
              stroke-width="2.25"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
          <svg v-else-if="orderClosed" class="confirmation-page__icon-svg" viewBox="0 0 48 48" fill="none">
            <circle cx="24" cy="24" r="22" stroke="currentColor" stroke-width="1.5" opacity="0.35" />
            <path d="M24 14v14" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" />
            <circle cx="24" cy="33" r="1.35" fill="currentColor" />
          </svg>
          <svg v-else class="confirmation-page__icon-svg" viewBox="0 0 48 48" fill="none">
            <circle cx="24" cy="24" r="22" stroke="currentColor" stroke-width="1.5" opacity="0.35" />
            <path
              d="M24 14v10l6 3.5"
              stroke="currentColor"
              stroke-width="2.25"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
        </div>
        <h1 class="confirmation-page__title font-display">{{ pageTitle }}</h1>
        <p class="confirmation-page__status">{{ statusLabel }}</p>
        <p v-if="leadMessage" class="confirmation-page__lead">{{ leadMessage }}</p>
        <NuxtLinkLocale
          v-if="paymentPending"
          to="/checkout"
          class="btn btn-primary confirmation-page__inline-cta"
          data-testid="receipt-missing"
        >
          {{ t("confirmation.returnCheckoutReceipt") }}
        </NuxtLinkLocale>
      </header>

      <div v-if="awaitingReview" data-testid="receipt-received" class="sr-only" aria-hidden="true" />

      <section class="confirmation-page__ref" aria-labelledby="confirmation-order-label">
        <p id="confirmation-order-label" class="confirmation-page__ref-label">{{ t("orders.number") }}</p>
        <p class="confirmation-page__ref-value font-display" dir="ltr" data-testid="order-number">{{ displayNumber }}</p>
        <button type="button" class="confirmation-page__copy-btn" @click="copyOrderNumber">
          {{ copied ? t("actions.copied") : t("checkout.copyNumber") }}
        </button>
      </section>

      <div v-if="firstItem" class="confirmation-page__compact">
        <img src="/media/product/baklava-hero.jpg.webp" alt="" width="48" height="48" class="confirmation-page__compact-thumb" />
        <div class="confirmation-page__compact-text">
          <p class="confirmation-page__compact-name">{{ t("brand.product") }}</p>
          <p class="confirmation-page__compact-meta">
            {{ formatWeight(firstItem.weight_g) }}
            <span aria-hidden="true"> · </span>
            {{ t("cart.packQuantity") }}: {{ firstItem.quantity }}
          </p>
        </div>
        <p class="confirmation-page__compact-total font-display">{{ formatMoney(order.total, order.currency) }}</p>
      </div>

      <div class="confirmation-page__actions">
        <NuxtLinkLocale :to="trackHref" class="btn btn-primary confirmation-page__track" data-testid="go-track">
          {{ t("confirmation.trackOrder") }}
        </NuxtLinkLocale>
        <NuxtLinkLocale to="/product" class="confirmation-page__shop-link">{{ t("confirmation.backToShop") }}</NuxtLinkLocale>
      </div>

      <section v-if="order.bank?.card_number && paymentPending" class="confirmation-page__pay" data-testid="bank-card">
        <h2 class="confirmation-page__pay-title">{{ t("checkout.paymentInfo") }}</h2>
        <p class="confirmation-page__pay-lead">{{ t("confirmation.payBeforeReceipt") }}</p>
        <BankCardPanel
          :holder="order.bank.holder"
          :card-number="order.bank.card_number"
          :sheba="order.bank.sheba"
          test-id="bank-card-number"
        />
      </section>

      <p v-if="paymentApproved" class="sr-only" data-testid="payment-approved">{{ t("confirmation.paymentApprovedBody") }}</p>
    </article>
  </div>
</template>
