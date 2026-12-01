<script setup lang="ts">
import { cartLineKey, initClientCart, quoteLineFor } from "~/composables/useCart"

definePageMeta({
  ssr: false,
  pageTransition: false,
})

const { t, locale } = useI18n()
const { formatMoney } = useFormatMoney()
if (import.meta.client) {
  initClientCart()
}

const cart = useCart()
const { items, quote, loading, remove, updateQuantity, refresh } = cart

const quoteError = ref(false)

onMounted(async () => {
  initClientCart()
  await refresh()
})

function formatWeight(w: number) {
  const locCode = locale.value === "fa" ? "fa-IR" : locale.value
  return `${new Intl.NumberFormat(locCode).format(w)} ${t("product.g")}`
}

function breakdownForItem(item: (typeof items.value)[0]) {
  return retailLineBreakdown(quoteLineFor(item, quote.value))
}

async function changeQty(index: number, delta: number) {
  updateQuantity(index, delta)
  quoteError.value = false
  await refresh()
  if (items.value.length && !quote.value) quoteError.value = true
}

async function removeLine(index: number) {
  remove(index)
  quoteError.value = false
  await refresh()
  if (items.value.length && !quote.value) quoteError.value = true
}

const cartPhase = computed((): "boot" | "empty" | "filled" => {
  if (!cart.hydrated.value) return "boot"
  return cart.items.value.length ? "filled" : "empty"
})

const showLayoutHeader = computed(() => cartPhase.value === "filled")
</script>

<template>
  <div class="retail-flow container-page">
    <header v-if="showLayoutHeader" class="retail-flow__head retail-flow__head--cart">
      <div>
        <h1 class="retail-flow__title font-display">{{ t("cart.pageTitle") }}</h1>
        <p class="retail-flow__subtitle">{{ t("cart.pageLead") }}</p>
      </div>
      <NuxtLinkLocale to="/product" class="retail-flow__back-link">{{ t("cart.continueShopping") }}</NuxtLinkLocale>
    </header>

    <ClientOnly>
      <div
        v-if="cartPhase === 'boot'"
        class="retail-flow__cart-layout retail-flow__cart-layout--boot"
        data-testid="cart-boot"
        aria-busy="true"
        aria-label="Loading cart"
      >
        <div class="retail-flow__cart-main retail-flow__cart-main--boot">
          <div class="retail-flow__boot-line" />
          <div class="retail-flow__boot-line retail-flow__boot-line--short" />
        </div>
        <aside class="retail-flow__summary retail-flow__summary--cart retail-flow__summary--boot">
          <div class="retail-flow__boot-line" />
          <div class="retail-flow__boot-line retail-flow__boot-line--short" />
        </aside>
      </div>

      <section
        v-else-if="cartPhase === 'empty'"
        class="retail-flow__empty retail-flow__empty--cart"
        data-testid="cart-empty-state"
        :aria-label="t('cart.emptyTitle')"
      >
        <div class="retail-flow__empty-icon-wrap" aria-hidden="true">
          <svg class="retail-flow__empty-icon" viewBox="0 0 72 72" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path
              d="M22 26h28l-2.4 26.2a2.25 2.25 0 0 1-2.23 2H26.63a2.25 2.25 0 0 1-2.23-2L22 26Z"
              stroke="currentColor"
              stroke-width="1.5"
              stroke-linejoin="round"
            />
            <path
              d="M28 26V21a8 8 0 0 1 16 0v5"
              stroke="currentColor"
              stroke-width="1.5"
              stroke-linecap="round"
            />
            <path
              d="M26 34h20"
              stroke="currentColor"
              stroke-width="1.25"
              stroke-linecap="round"
              opacity="0.35"
            />
          </svg>
        </div>
        <h1 class="retail-flow__empty-title font-display">{{ t("cart.emptyTitle") }}</h1>
        <p class="retail-flow__empty-lead">{{ t("cart.emptyLead") }}</p>
        <div class="retail-flow__empty-actions">
          <NuxtLinkLocale to="/product" class="btn btn-primary retail-flow__empty-cta">{{ t("cart.viewProduct") }}</NuxtLinkLocale>
          <NuxtLinkLocale to="/" class="retail-flow__empty-secondary">{{ t("cart.browseHome") }}</NuxtLinkLocale>
        </div>
      </section>

    <div v-else class="retail-flow__cart-layout" data-testid="cart-layout">
      <div class="retail-flow__cart-main">
        <p v-if="quoteError" class="retail-flow__banner retail-flow__banner--warn" role="alert">{{ t("cart.quoteError") }}</p>
        <ul class="retail-flow__lines">
          <li v-for="(item, i) in items" :key="cartLineKey(item)" class="retail-flow__line">
            <div class="retail-flow__line-media">
              <img src="/images/product/baklava-hero.jpg" alt="" width="104" height="104" class="retail-flow__line-img" />
            </div>
            <div class="retail-flow__line-body">
              <div class="retail-flow__line-head">
                <p class="retail-flow__line-name">{{ t("brand.product") }}</p>
                <button
                  type="button"
                  class="retail-flow__line-remove"
                  :aria-label="t('cart.removeItem')"
                  @click="removeLine(i)"
                >
                  <svg viewBox="0 0 20 20" fill="none" aria-hidden="true" class="retail-flow__line-remove-icon">
                    <path
                      d="M4 6h12M8 6V4.5A1.5 1.5 0 0 1 9.5 3h1A1.5 1.5 0 0 1 12 4.5V6m2 0v10.5A1.5 1.5 0 0 1 12.5 18h-5A1.5 1.5 0 0 1 6 16.5V6h8Z"
                      stroke="currentColor"
                      stroke-width="1.35"
                      stroke-linecap="round"
                      stroke-linejoin="round"
                    />
                  </svg>
                  <span>{{ t("cart.remove") }}</span>
                </button>
              </div>
              <dl v-if="breakdownForItem(item)" class="retail-flow__line-specs">
                <div class="retail-flow__line-spec">
                  <dt>{{ t("cart.weightPerPackage") }}</dt>
                  <dd>{{ formatWeight(breakdownForItem(item)!.weightG) }}</dd>
                </div>
                <div class="retail-flow__line-spec">
                  <dt>{{ t("cart.packQuantity") }}</dt>
                  <dd>{{ breakdownForItem(item)!.packQty }}</dd>
                </div>
                <div class="retail-flow__line-spec">
                  <dt>{{ t("cart.totalBaklavaWeight") }}</dt>
                  <dd>{{ formatWeight(breakdownForItem(item)!.totalBaklavaWeightG) }}</dd>
                </div>
                <div class="retail-flow__line-spec retail-flow__line-spec--wide">
                  <dt>{{ t("product.packaging") }}</dt>
                  <dd>{{ t(`packaging.${item.packaging_code}`) }}</dd>
                </div>
              </dl>
              <div v-if="breakdownForItem(item)" class="retail-flow__line-prices">
                <p class="retail-flow__line-unit">
                  {{ t("cart.baklavaPerPackage") }}: {{ formatMoney(breakdownForItem(item)!.baklavaPerPack, quote?.currency) }}
                </p>
                <p v-if="breakdownForItem(item)!.packagingPerPack > 0" class="retail-flow__line-unit">
                  {{ t("cart.packagingPerPackage") }}: {{ formatMoney(breakdownForItem(item)!.packagingPerPack, quote?.currency) }}
                </p>
              </div>
              <div class="retail-flow__line-foot">
                <div class="retail-flow__line-qty" role="group" :aria-label="t('cart.packQuantity')">
                  <button
                    type="button"
                    class="retail-flow__qty-btn"
                    :disabled="item.quantity <= 1 || loading"
                    :aria-label="t('cart.decreaseQty')"
                    @click="changeQty(i, -1)"
                  >
                    −
                  </button>
                  <span class="retail-flow__qty-value" aria-live="polite">{{ item.quantity }}</span>
                  <button
                    type="button"
                    class="retail-flow__qty-btn"
                    :disabled="loading"
                    :aria-label="t('cart.increaseQty')"
                    @click="changeQty(i, 1)"
                  >
                    +
                  </button>
                </div>
                <p v-if="breakdownForItem(item)" class="retail-flow__line-total font-display">
                  {{ formatMoney(breakdownForItem(item)!.lineTotal, quote?.currency) }}
                </p>
              </div>
            </div>
          </li>
        </ul>
      </div>

      <aside class="retail-flow__summary retail-flow__summary--cart" :aria-busy="loading">
        <h2 class="retail-flow__summary-title">{{ t("cart.orderSummary") }}</h2>
        <p v-if="loading" class="retail-flow__summary-loading">{{ t("cart.updating") }}</p>
        <template v-if="quote">
          <dl class="retail-flow__summary-rows">
            <div class="retail-flow__summary-row">
              <dt>{{ t("cart.subtotal") }}</dt>
              <dd>{{ formatMoney(quote.subtotal, quote.currency) }}</dd>
            </div>
            <div class="retail-flow__summary-row">
              <dt>{{ t("cart.shipping") }}</dt>
              <dd>{{ formatMoney(quote.shipping_cost, quote.currency) }}</dd>
            </div>
          </dl>
          <p class="retail-flow__summary-shipping-note">{{ t("checkout.shippingIncludedNote") }}</p>
          <div class="retail-flow__summary-total">
            <span>{{ t("cart.payable") }}</span>
            <span class="font-display">{{ formatMoney(quote.total, quote.currency) }}</span>
          </div>
        </template>
        <NuxtLinkLocale
          to="/checkout"
          class="btn btn-primary w-full retail-flow__checkout-cta"
          data-testid="cart-checkout"
          :class="{ 'retail-flow__checkout-cta--pending': loading }"
        >
          {{ t("cart.continueCheckout") }}
        </NuxtLinkLocale>
        <p class="retail-flow__summary-note">{{ t("checkout.payNote") }}</p>
      </aside>
    </div>

      <template #fallback>
        <div
          class="retail-flow__cart-layout retail-flow__cart-layout--boot"
          data-testid="cart-boot"
          aria-busy="true"
          aria-label="Loading cart"
        >
          <div class="retail-flow__cart-main retail-flow__cart-main--boot">
            <div class="retail-flow__boot-line" />
            <div class="retail-flow__boot-line retail-flow__boot-line--short" />
          </div>
          <aside class="retail-flow__summary retail-flow__summary--cart retail-flow__summary--boot">
            <div class="retail-flow__boot-line" />
            <div class="retail-flow__boot-line retail-flow__boot-line--short" />
          </aside>
        </div>
      </template>
    </ClientOnly>
  </div>
</template>
