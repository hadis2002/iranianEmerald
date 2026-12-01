<script setup lang="ts">
const { t } = useI18n()

type FaqItem = { q: string; a: string }

const sections = computed(() => [
  {
    id: "retail",
    title: t("purchaseGuide.catRetail"),
    items: [1, 2, 3, 4, 5, 6, 7].map((n) => ({
      q: t(`purchaseGuide.retail${n}q`),
      a: t(`purchaseGuide.retail${n}a`),
    })) as FaqItem[],
  },
  {
    id: "payment",
    title: t("purchaseGuide.catPayment"),
    items: [1, 2, 3].map((n) => ({ q: t(`purchaseGuide.pay${n}q`), a: t(`purchaseGuide.pay${n}a`) })),
  },
  {
    id: "shipping",
    title: t("purchaseGuide.catShipping"),
    items: [1, 2, 3, 4].map((n) => ({ q: t(`purchaseGuide.ship${n}q`), a: t(`purchaseGuide.ship${n}a`) })),
  },
  {
    id: "product",
    title: t("purchaseGuide.catProduct"),
    items: [1, 2, 3, 4].map((n) => ({ q: t(`purchaseGuide.prod${n}q`), a: t(`purchaseGuide.prod${n}a`) })),
  },
  {
    id: "wholesale",
    title: t("purchaseGuide.catWholesale"),
    items: [1, 2].map((n) => ({ q: t(`purchaseGuide.ws${n}q`), a: t(`purchaseGuide.ws${n}a`) })),
  },
  {
    id: "export",
    title: t("purchaseGuide.catExport"),
    items: [1, 2].map((n) => ({ q: t(`purchaseGuide.ex${n}q`), a: t(`purchaseGuide.ex${n}a`) })),
  },
])

useSeoMeta({
  title: () => t("purchaseGuide.title"),
  description: () => t("purchaseGuide.intro"),
})
</script>

<template>
  <div class="guide-page">
    <div class="container-page guide-page__shell">
      <header class="guide-page__hero">
        <p class="guide-page__kicker">{{ t("purchaseGuide.kicker") }}</p>
        <h1 class="guide-page__title font-display">{{ t("purchaseGuide.title") }}</h1>
        <p class="guide-page__intro">{{ t("purchaseGuide.intro") }}</p>
      </header>

      <aside class="guide-page__aside">
        <div class="guide-page__quick">
          <p class="guide-page__quick-label">{{ t("purchaseGuide.quickLinks") }}</p>
          <div class="guide-page__quick-links">
            <NuxtLinkLocale to="/product" class="guide-quick-link">{{ t("actions.shopNow") }}</NuxtLinkLocale>
            <NuxtLinkLocale to="/cart" class="guide-quick-link">{{ t("nav.cart") }}</NuxtLinkLocale>
            <NuxtLinkLocale to="/track-order" class="guide-quick-link">{{ t("nav.track") }}</NuxtLinkLocale>
            <NuxtLinkLocale to="/support" class="guide-quick-link">{{ t("nav.support") }}</NuxtLinkLocale>
          </div>
        </div>

        <nav class="guide-page__nav" :aria-label="t('purchaseGuide.tocLabel')">
          <a
            v-for="sec in sections"
            :key="sec.id"
            :href="`#faq-${sec.id}`"
            class="guide-page__nav-link"
          >
            {{ sec.title }}
          </a>
        </nav>
      </aside>

      <div class="guide-page__main">
        <aside class="guide-page__payment-card" aria-labelledby="guide-payment-title">
          <h2 id="guide-payment-title" class="guide-page__payment-title">{{ t("purchaseGuide.paymentCardTitle") }}</h2>
          <p class="guide-page__payment-text">{{ t("purchaseGuide.paymentCardText") }}</p>
        </aside>

        <section
          v-for="sec in sections"
          :id="`faq-${sec.id}`"
          :key="sec.id"
          class="guide-section"
          :aria-labelledby="`guide-cat-${sec.id}`"
        >
          <h2 :id="`guide-cat-${sec.id}`" class="guide-section__title font-display">{{ sec.title }}</h2>
          <div class="guide-faq">
            <details v-for="(item, i) in sec.items" :key="i" class="guide-faq__item">
              <summary class="guide-faq__summary">
                <span class="guide-faq__question">{{ item.q }}</span>
                <span class="guide-faq__chevron" aria-hidden="true" />
              </summary>
              <div class="guide-faq__answer">
                <p>{{ item.a }}</p>
              </div>
            </details>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>
