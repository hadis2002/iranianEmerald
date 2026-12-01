<script setup lang="ts">
import { ingredientPhotoSrc, packagingPhotoSrc } from "~/utils/productVisuals"

const { t, locale } = useI18n()
const { request } = useApi()
const { add } = useCart()
const { show } = useToast()
const { formatMoney } = useFormatMoney()
const loc = useLocLabel()
const localePath = useLocalePath()

const weights = [250, 500, 1000, 1500, 2000] as const

const { data: product } = await useLocaleAsyncData("product", (loc) =>
  request<any>("/api/v1/products/damghan-baklava", { query: { locale: loc } }).catch(() => null)
)
const { data: packs } = await useLocaleAsyncData("packs-retail", (loc) =>
  request<any[]>("/api/v1/packaging", { query: { channel: "retail", locale: loc } }).catch(() => [])
)

const weight = ref<number>(500)
const customWeightInput = ref("500")
const weightError = ref("")
const quantity = ref(1)
const packaging = ref("")
const quote = ref<any>(null)
const error = ref("")
const activeImage = ref(0)
const adding = ref(false)

const galleryImages = computed(() => {
  const fallback = [
    "/images/product/damghan-baklava-gallery-v1.png",
    "/images/product/damghan-baklava-macro-v1.png",
    "/images/product/baklava-box.jpg",
    "/images/product/baklava-detail.jpg",
  ]
  const api = ((product.value?.images as string[] | undefined) ?? []).filter(Boolean)
  if (!api.length) return fallback
  const merged = [...fallback]
  for (const src of api) {
    if (!merged.includes(src)) merged.push(src)
  }
  return merged.slice(0, 4)
})

function setGalleryIndex(i: number) {
  activeImage.value = i
}

const highlights = computed(() => [1, 2, 3, 4, 5].map((i) => t(`product.highlight${i}`)))
const highlightIconNames = ["pistachio", "layers", "aroma", "diamond", "luxury"] as const


function normalizePackText(text: string | undefined | null) {
  if (!text) return text
  return text
    .replace(/کلکسیون ویژه خانه دامغان/g, "کلکسیون ویژه نگین سبز ایران")
    .replace(/Maison Damghan collection/gi, "Negin Sabz Iran collection")
}

const aboutParagraphs = computed(() =>
  t("product.aboutBody")
    .split("\n\n")
    .map((p) => p.trim())
    .filter(Boolean),
)

const introLead = computed(() => aboutParagraphs.value[0] ?? "")
const introDetail = computed(() => aboutParagraphs.value[1] ?? "")

const retailPacks = computed(() =>
  (packs.value || []).filter((p) => p.code !== "bulk" && !(p.channels?.length === 1 && p.channels[0] === "export")),
)

const packsForWeight = computed(() =>
  retailPacks.value.filter((p) => weight.value >= p.min_weight_g && weight.value <= p.max_weight_g),
)

watch(
  packsForWeight,
  (list) => {
    if (!list.length) return
    if (!list.some((p) => p.code === packaging.value)) packaging.value = list[0].code
  },
  { immediate: true },
)

watch([weight, quantity, packaging], refreshQuote, { immediate: true })

const weightValid = computed(() => isValidRetailWeightGrams(weight.value))
const quoteBreakdown = computed(() => retailLineBreakdown(quoteLine.value))
const quoteLine = computed(() => quote.value?.items?.[0] ?? null)

const pricePerKgLabel = computed(() => {
  const perKg = Number(quoteLine.value?.unit_price_per_kg)
  if (!Number.isFinite(perKg) || !quote.value) return null
  return formatMoney(perKg, quote.value.currency)
})

const canAddToCart = computed(
  () => weightValid.value && !weightError.value && !!quote.value && !!packaging.value && !!quoteLine.value,
)

async function refreshQuote() {
  if (!packaging.value) return
  if (!isValidRetailWeightGrams(weight.value)) {
    quote.value = null
    return
  }
  try {
    quote.value = await request("/api/v1/pricing/quote", {
      method: "POST",
      body: {
        items: [
          {
            product_slug: "damghan-baklava",
            packaging_code: packaging.value,
            weight_g: weight.value,
            quantity: quantity.value,
          },
        ],
        channel: "retail",
      },
    })
    error.value = ""
  } catch (err: any) {
    quote.value = null
    error.value = err.message || t("errors.validation")
  }
}

function line() {
  return {
    product_slug: "damghan-baklava",
    packaging_code: packaging.value,
    weight_g: weight.value,
    quantity: Math.max(1, Number(quantity.value) || 1),
  }
}

function formatWeight(w: number) {
  const locCode = locale.value === "fa" ? "fa-IR" : locale.value
  return `${new Intl.NumberFormat(locCode).format(w)} ${t("product.g")}`
}

function selectWeight(w: number) {
  weight.value = w
  customWeightInput.value = String(w)
  weightError.value = ""
}

function onCustomWeightInput() {
  const parsed = parseRetailWeightGrams(customWeightInput.value)
  if (parsed === null) {
    weightError.value = t("product.weightInvalid")
    return
  }
  weightError.value = ""
  if (weight.value !== parsed) weight.value = parsed
}

function onCustomWeightBlur() {
  onCustomWeightInput()
}

function selectPack(code: string) {
  packaging.value = code
}

const packPreview = ref<{ src: string; alt: string } | null>(null)
const packPreviewCloseBtn = ref<HTMLButtonElement | null>(null)

function openPackPreview(pack: { code: string; title?: string }) {
  packPreview.value = {
    src: packagingPhotoSrc(pack.code),
    alt: normalizePackText(pack.title) ?? pack.code,
  }
  if (import.meta.client) document.body.style.overflow = "hidden"
  nextTick(() => packPreviewCloseBtn.value?.focus())
}

function closePackPreview() {
  packPreview.value = null
  if (import.meta.client) document.body.style.overflow = ""
}

function onPackPreviewKeydown(e: KeyboardEvent) {
  if (e.key === "Escape") closePackPreview()
}

onMounted(() => {
  if (import.meta.client) window.addEventListener("keydown", onPackPreviewKeydown)
})

onUnmounted(() => {
  if (import.meta.client) {
    window.removeEventListener("keydown", onPackPreviewKeydown)
    document.body.style.overflow = ""
  }
})

function decrementQty() {
  if (quantity.value > 1) quantity.value -= 1
}

function incrementQty() {
  quantity.value += 1
}

async function goCart() {
  if (!canAddToCart.value || adding.value) return
  adding.value = true
  try {
    add(line())
    show(t("product.addedToCart"))
    await navigateTo(localePath("/cart"))
  } finally {
    adding.value = false
  }
}

useSeoMeta({
  title: () => t("meta.productTitle"),
  description: () => t("meta.productDescription"),
  ogImage: "/images/product/baklava-hero.jpg",
})

const siteUrl = useRuntimeConfig().public.siteUrl
const productSchema = computed(() =>
  JSON.stringify({
    "@context": "https://schema.org",
    "@type": "Product",
    name: product.value?.name || t("meta.productTitle"),
    description: product.value?.description || t("meta.productDescription"),
    image: `${siteUrl}/images/product/baklava-hero.jpg`,
    brand: { "@type": "Brand", name: t("brand.name") },
    offers: {
      "@type": "Offer",
      priceCurrency: "IRR",
      availability: "https://schema.org/InStock",
      url: `${siteUrl}/en/product`,
    },
  }),
)
useHead({
  script: computed(() => [{ type: "application/ld+json", innerHTML: productSchema.value }]),
})
</script>

<template>
  <main v-if="product" class="product-detail">
    <div class="product-detail__hero">
      <section class="product-media" data-testid="product-gallery" :aria-label="product.name">
        <div class="product-media__stage">
          <Transition name="pdp-fade" mode="out-in">
            <img :key="galleryImages[activeImage]" :src="galleryImages[activeImage]" :alt="product.name" width="1400" height="1200" decoding="async" />
          </Transition>
          <div class="product-media__veil" aria-hidden="true" />
          <div class="product-media__caption">
            <span>{{ t("brand.name") }}</span>
            <strong>{{ t("product.highlight1") }}</strong>
          </div>
          <span class="product-media__count" dir="ltr">0{{ activeImage + 1 }} / 0{{ galleryImages.length }}</span>
        </div>
        <div class="product-media__thumbs" role="tablist" :aria-label="product.name">
          <button v-for="(img, i) in galleryImages" :key="img + i" type="button" role="tab" :aria-selected="activeImage === i" :class="{ active: activeImage === i }" @click="setGalleryIndex(i)">
            <img :src="img" alt="" width="180" height="180" loading="lazy" decoding="async" />
            <span dir="ltr">0{{ i + 1 }}</span>
          </button>
        </div>
      </section>

      <section class="product-purchase">
        <header class="product-purchase__intro">
          <p class="product-purchase__eyebrow"><span />{{ t("product.editorialHeading") }}</p>
          <h1>{{ product.name }}</h1>
          <p v-if="introLead" class="product-purchase__lead">{{ introLead }}</p>
          <ul class="product-purchase__signals">
            <li>{{ t("product.highlight1") }}</li>
            <li>{{ t("product.highlight3") }}</li>
            <li>{{ t("product.highlight4") }}</li>
          </ul>
        </header>

        <div v-if="quoteBreakdown" class="product-price" aria-live="polite">
          <div><span>{{ t("product.baklavaPerPackage") }}</span><strong>{{ formatMoney(quoteBreakdown.perPackSubtotal, quote.currency) }}</strong></div>
          <p v-if="pricePerKgLabel">{{ t("product.pricePerKg") }} · {{ pricePerKgLabel }}</p>
        </div>

        <div class="product-options">
          <fieldset class="product-option product-option--weight">
            <legend><b>۱</b><span>{{ t("product.weightPerPackage") }}</span><small>{{ formatWeight(weight) }}</small></legend>
            <div class="product-weight" role="radiogroup" :aria-label="t('product.selectWeight')">
              <button v-for="w in weights" :key="w" type="button" role="radio" :aria-checked="weight === w" :class="{ active: weight === w }" @click="selectWeight(w)">
                <strong>{{ new Intl.NumberFormat(locale === 'fa' ? 'fa-IR' : locale).format(w) }}</strong><small>{{ t("product.g") }}</small><i aria-hidden="true" />
              </button>
            </div>
            <label class="product-custom-weight" for="product-custom-weight-new">
              <span>{{ t("product.customWeight") }}</span>
              <span class="product-custom-weight__field"><input id="product-custom-weight-new" v-model="customWeightInput" type="text" inputmode="numeric" pattern="[0-9]*" data-testid="custom-weight" :aria-invalid="!!weightError" @blur="onCustomWeightBlur" @change="onCustomWeightInput" /><small>{{ t("product.g") }}</small></span>
            </label>
            <p class="product-option__hint">{{ t("product.weightLimitHint") }}</p>
            <p v-if="weightError" class="product-option__error" role="alert">{{ weightError }}</p>
          </fieldset>

          <fieldset class="product-option product-option--packaging">
            <legend><b>۲</b><span>{{ t("product.packaging") }}</span><small>{{ packsForWeight.length }}</small></legend>
            <div class="product-packages" role="radiogroup" :aria-label="t('product.packaging')">
              <button v-for="(pack, packIndex) in packsForWeight" :key="pack.code" type="button" role="radio" :aria-checked="packaging === pack.code" :class="{ active: packaging === pack.code }" :data-testid="packIndex === 0 ? 'packaging-select-trigger' : undefined" @click="selectPack(pack.code)">
                <span class="product-packages__photo" role="button" tabindex="0" :aria-label="t('product.packagingPreviewZoom')" @click.stop="openPackPreview(pack)" @keydown.enter.stop.prevent="openPackPreview(pack)"><img :src="packagingPhotoSrc(pack.code)" :alt="normalizePackText(pack.title) ?? pack.code" width="180" height="180" loading="lazy" /><em aria-hidden="true">＋</em></span>
                <span class="product-packages__copy"><strong>{{ normalizePackText(pack.title) }}</strong><small v-if="pack.description">{{ normalizePackText(pack.description) }}</small><b v-if="Number(pack.extra_price)">+ {{ formatMoney(pack.extra_price) }}</b></span>
                <i aria-hidden="true" />
              </button>
            </div>
          </fieldset>

          <fieldset class="product-option product-option--quantity">
            <legend><b>۳</b><span>{{ t("product.quantityPackages") }}</span></legend>
            <p>{{ t("product.packageQtyHint") }}</p>
            <div class="product-quantity">
              <button type="button" data-testid="qty-minus" :disabled="quantity <= 1" @click="decrementQty">−</button>
              <strong aria-live="polite">{{ quantity }}</strong>
              <button type="button" data-testid="qty-plus" @click="incrementQty">+</button>
            </div>
          </fieldset>
        </div>

        <div class="product-checkout">
          <div v-if="quoteBreakdown" class="product-checkout__total"><span>{{ t("cart.total") }}<small>{{ quantity }} × {{ formatWeight(weight) }}</small></span><strong>{{ formatMoney(quoteBreakdown.lineTotal, quote.currency) }}</strong></div>
          <button type="button" class="product-checkout__button" data-testid="add-to-cart" :disabled="!canAddToCart || adding" @click="goCart"><span>{{ adding ? t("loading") : t("actions.addToCart") }}</span><b aria-hidden="true">←</b></button>
          <p>{{ t("product.paymentNote") }} <NuxtLinkLocale to="/purchase-guide">{{ t("purchaseGuide.link") }}</NuxtLinkLocale></p>
          <p v-if="error && weightValid" class="product-option__error">{{ error }}</p>
        </div>
      </section>
    </div>

    <div class="container-page product-detail__story">
      <section class="product-essentials" aria-labelledby="product-essentials-title">
        <header><p>{{ t("product.editorialHeading") }}</p><h2 id="product-essentials-title">{{ t("product.highlightsTitle") }}</h2><span>{{ introDetail }}</span></header>
        <ul><li v-for="(item, i) in highlights" :key="`essential-${i}`"><b dir="ltr">0{{ i + 1 }}</b><ProductStoryIcon :name="highlightIconNames[i] ?? 'ornament'" aria-hidden="true" /><span>{{ item }}</span></li></ul>
      </section>

      <section class="product-ingredients" aria-labelledby="product-ingredients-title">
        <header><p>{{ t("product.editorialHeading") }}</p><h2 id="product-ingredients-title">{{ t("product.ingredientsTitle") }}</h2></header>
        <ul><li v-for="item in product.ingredients" :key="item.key"><img :src="ingredientPhotoSrc(item.key)" :alt="loc(item.name) || item.name" width="420" height="320" loading="lazy" /><span>{{ loc(item.name) || item.name }}</span></li></ul>
      </section>
    </div>

    <div class="product-mobile-buy">
      <div v-if="quoteBreakdown"><small>{{ t("cart.total") }}</small><strong>{{ formatMoney(quoteBreakdown.lineTotal, quote.currency) }}</strong></div>
      <button type="button" :disabled="!canAddToCart || adding" @click="goCart">{{ adding ? t("loading") : t("actions.addToCart") }}</button>
    </div>
  </main>

  <Teleport to="body">
    <div v-if="packPreview" class="pdp-pack-lightbox" @click.self="closePackPreview">
      <div class="pdp-pack-lightbox__dialog" role="dialog" aria-modal="true" :aria-label="t('product.packagingPreviewDialog')">
        <button ref="packPreviewCloseBtn" type="button" class="pdp-pack-lightbox__close" :aria-label="t('product.packagingPreviewClose')" @click="closePackPreview">×</button>
        <img :src="packPreview.src" :alt="packPreview.alt" class="pdp-pack-lightbox__img" decoding="async" />
        <p class="pdp-pack-lightbox__caption">{{ packPreview.alt }}</p>
      </div>
    </div>
  </Teleport>

  <div v-if="false" class="product-page pdp">
    <div class="container-page pdp__shell">
      <div class="pdp__hero">
        <div class="pdp__gallery" data-testid="product-gallery">
          <div class="pdp__stage">
            <Transition name="pdp-fade" mode="out-in">
              <img
                :key="galleryImages[activeImage]"
                :src="galleryImages[activeImage]"
                :alt="product.name"
                class="pdp__photo"
                width="960"
                height="960"
                decoding="async"
              />
            </Transition>
            <div class="pdp__image-wash" aria-hidden="true" />
            <div class="pdp__image-note">
              <span class="pdp__image-note-mark" aria-hidden="true" />
              <span>{{ t("product.highlight1") }}</span>
            </div>
            <span class="pdp__image-count" dir="ltr">{{ activeImage + 1 }} / {{ galleryImages.length }}</span>
          </div>
          <div v-if="galleryImages.length > 1" class="pdp__thumbs" role="tablist" :aria-label="product.name">
            <button
              v-for="(img, i) in galleryImages"
              :key="img + i"
              type="button"
              role="tab"
              class="pdp__thumb"
              :class="{ 'pdp__thumb--on': activeImage === i }"
              :aria-selected="activeImage === i"
              :aria-label="`${i + 1} / ${galleryImages.length}`"
              @click="setGalleryIndex(i)"
            >
              <img :src="img" alt="" width="120" height="120" loading="lazy" decoding="async" />
            </button>
          </div>
        </div>

        <div class="pdp__shop">
          <header class="pdp__head">
            <p class="pdp__brand">{{ t("brand.name") }}</p>
            <h1 class="pdp__title font-display">{{ product.name }}</h1>
            <p class="pdp__tagline font-display">{{ t("product.editorialHeading") }}</p>
            <p v-if="introLead" class="pdp__desc">{{ introLead }}</p>
            <p v-if="introDetail" class="pdp__desc pdp__desc--muted">{{ introDetail }}</p>
            <div class="pdp__sensory-pills" aria-label="product highlights">
              <span>{{ t("product.highlight2") }}</span>
              <span>{{ t("product.highlight3") }}</span>
              <span>{{ t("product.highlight4") }}</span>
            </div>
          </header>

          <div v-if="quoteBreakdown && pricePerKgLabel" class="pdp__spot-price">
            <p class="pdp__spot-amount font-display">
              {{ formatMoney(quoteBreakdown.perPackSubtotal, quote.currency) }}
            </p>
            <p class="pdp__spot-meta">
              <span>{{ t("product.baklavaPerPackage") }}</span>
              <span class="pdp__spot-dot" aria-hidden="true">·</span>
              <span>{{ t("product.pricePerKg") }} {{ pricePerKgLabel }}</span>
            </p>
          </div>

          <div class="pdp__configure">
            <div class="pdp__group">
              <p class="pdp__label">{{ t("product.weightPerPackage") }}</p>
              <div class="pdp-weights" role="radiogroup" :aria-label="t('product.selectWeight')">
                <button
                  v-for="w in weights"
                  :key="w"
                  type="button"
                  role="radio"
                  :aria-checked="weight === w"
                  class="pdp-weights__btn"
                  :class="{ 'pdp-weights__btn--on': weight === w }"
                  @click="selectWeight(w)"
                >
                  {{ formatWeight(w) }}
                </button>
              </div>
              <div class="pdp-weights__custom">
                <label class="pdp__sublabel" for="product-custom-weight">{{ t("product.customWeight") }}</label>
                <input
                  id="product-custom-weight"
                  v-model="customWeightInput"
                  type="text"
                  inputmode="numeric"
                  pattern="[0-9]*"
                  class="field pdp-weights__input"
                  data-testid="custom-weight"
                  :aria-invalid="!!weightError"
                  @blur="onCustomWeightBlur"
                  @change="onCustomWeightInput"
                />
              </div>
              <p class="pdp__hint">{{ t("product.weightLimitHint") }}</p>
              <p v-if="weightError" class="pdp__error" role="alert">{{ weightError }}</p>
            </div>

            <div class="pdp__group">
              <p class="pdp__label">{{ t("product.packaging") }}</p>
              <div class="pdp-packs" role="radiogroup" :aria-label="t('product.packaging')">
                <button
                  v-for="(pack, packIndex) in packsForWeight"
                  :key="pack.code"
                  type="button"
                  role="radio"
                  :aria-checked="packaging === pack.code"
                  class="pdp-packs__option"
                  :class="{ 'pdp-packs__option--on': packaging === pack.code }"
                  :data-testid="packIndex === 0 ? 'packaging-select-trigger' : undefined"
                  @click="selectPack(pack.code)"
                >
                  <span class="pdp-packs__visual">
                    <span
                      role="button"
                      tabindex="0"
                      class="pdp-packs__zoom"
                      :aria-label="t('product.packagingPreviewZoom')"
                      @click.stop="openPackPreview(pack)"
                      @keydown.enter.stop.prevent="openPackPreview(pack)"
                      @keydown.space.stop.prevent="openPackPreview(pack)"
                    >
                      <img
                        :src="packagingPhotoSrc(pack.code)"
                        :alt="normalizePackText(pack.title) ?? pack.code"
                        class="pdp-packs__thumb"
                        width="72"
                        height="72"
                        loading="lazy"
                        decoding="async"
                      />
                      <span class="pdp-packs__zoom-hint" aria-hidden="true">{{ t("product.packagingPreviewZoom") }}</span>
                    </span>
                  </span>
                  <span class="pdp-packs__body">
                    <span class="pdp-packs__name">{{ normalizePackText(pack.title) }}</span>
                    <span v-if="pack.description" class="pdp-packs__desc">{{ normalizePackText(pack.description) }}</span>
                  </span>
                  <span class="pdp-packs__meta">
                    <span v-if="Number(pack.extra_price)" class="pdp-packs__fee">+ {{ formatMoney(pack.extra_price) }}</span>
                    <span class="pdp-packs__radio" aria-hidden="true" />
                  </span>
                </button>
              </div>
            </div>

            <div class="pdp__group pdp__group--qty">
              <p class="pdp__label">{{ t("product.quantityPackages") }}</p>
              <p class="pdp__hint pdp__hint--qty">{{ t("product.packageQtyHint") }}</p>
              <div class="pdp-qty">
                <button
                  type="button"
                  class="pdp-qty__btn"
                  data-testid="qty-minus"
                  :disabled="quantity <= 1"
                  :aria-label="t('product.quantity')"
                  @click="decrementQty"
                >
                  −
                </button>
                <span class="pdp-qty__val" aria-live="polite">{{ quantity }}</span>
                <button
                  type="button"
                  class="pdp-qty__btn"
                  data-testid="qty-plus"
                  :aria-label="t('product.quantity')"
                  @click="incrementQty"
                >
                  +
                </button>
              </div>
            </div>
          </div>

          <div class="pdp__footer">
            <div v-if="quoteBreakdown" class="pdp-summary" :aria-label="t('product.orderPreview')">
              <div class="pdp-summary__config">
                <div class="pdp-summary__row">
                  <span class="pdp-summary__label">{{ t("product.weightPerPackageShort") }}</span>
                  <span class="pdp-summary__value">{{ formatWeight(quoteBreakdown.weightG) }}</span>
                </div>
                <div class="pdp-summary__row">
                  <span class="pdp-summary__label">{{ t("product.baklavaPerPackage") }}</span>
                  <span class="pdp-summary__value">{{ formatMoney(quoteBreakdown.baklavaPerPack, quote.currency) }}</span>
                </div>
                <div v-if="quoteBreakdown.packagingPerPack > 0" class="pdp-summary__row">
                  <span class="pdp-summary__label">{{ t("product.packagingCost") }}</span>
                  <span class="pdp-summary__value">{{ formatMoney(quoteBreakdown.packagingPerPack, quote.currency) }}</span>
                </div>
                <div class="pdp-summary__row">
                  <span class="pdp-summary__label">{{ t("product.packQuantity") }}</span>
                  <span class="pdp-summary__value">{{ quoteBreakdown.packQty }}</span>
                </div>
              </div>

              <div class="pdp-summary__total">
                <span class="pdp-summary__total-label">{{ t("cart.total") }}</span>
                <span class="pdp-summary__total-amount font-display">
                  {{ formatMoney(quoteBreakdown.lineTotal, quote.currency) }}
                </span>
              </div>

              <button
                type="button"
                class="btn btn-primary pdp-summary__cta"
                data-testid="add-to-cart"
                :disabled="!canAddToCart || adding"
                @click="goCart"
              >
                {{ adding ? t("loading") : t("actions.addToCart") }}
              </button>

              <p class="pdp-summary__pay">
                {{ t("product.paymentNote") }}
                <NuxtLinkLocale to="/purchase-guide" class="pdp-summary__guide">{{ t("purchaseGuide.link") }}</NuxtLinkLocale>
              </p>
            </div>
            <p v-else-if="error && weightValid" class="pdp__error">{{ error }}</p>
          </div>
        </div>
      </div>

      <section class="pdp__editorial product-editorial" aria-label="product information">
        <section class="pdp-ed pdp-ed--highlights" aria-labelledby="pdp-highlights-title">
          <h2 id="pdp-highlights-title" class="pdp-ed__title">{{ t("product.highlightsTitle") }}</h2>
          <ul class="pdp-highlights">
            <li v-for="(item, i) in highlights" :key="'hl-' + i" class="pdp-highlights__item pdp-feature-card">
              <ProductStoryIcon
                :name="highlightIconNames[i] ?? 'ornament'"
                class="pdp-highlights__icon"
                aria-hidden="true"
              />
              <span class="pdp-highlights__text">{{ item }}</span>
            </li>
          </ul>
        </section>

        <section class="pdp-ed pdp-ed--ingredients" aria-labelledby="pdp-ingredients-title">
          <h2 id="pdp-ingredients-title" class="pdp-ed__title">{{ t("product.ingredientsTitle") }}</h2>
          <ul class="pdp-ingredients">
            <li v-for="item in product.ingredients" :key="item.key" class="pdp-ingredients__item pdp-ingredient-photo-card">
              <div class="pdp-ingredients__photo-wrap">
                <img
                  :src="ingredientPhotoSrc(item.key)"
                  :alt="loc(item.name) || item.name"
                  class="pdp-ingredients__photo"
                  width="320"
                  height="320"
                  loading="lazy"
                  decoding="async"
                />
              </div>
              <span class="pdp-ingredients__name">{{ loc(item.name) || item.name }}</span>
            </li>
          </ul>
        </section>
      </section>
    </div>

    <Teleport to="body">
      <div
        v-if="packPreview"
        class="pdp-pack-lightbox"
        @click.self="closePackPreview"
      >
        <div
          class="pdp-pack-lightbox__dialog"
          role="dialog"
          aria-modal="true"
          :aria-label="t('product.packagingPreviewDialog')"
        >
          <button
            ref="packPreviewCloseBtn"
            type="button"
            class="pdp-pack-lightbox__close"
            :aria-label="t('product.packagingPreviewClose')"
            @click="closePackPreview"
          >
            ×
          </button>
          <img
            :src="packPreview.src"
            :alt="packPreview.alt"
            class="pdp-pack-lightbox__img"
            decoding="async"
          />
          <p class="pdp-pack-lightbox__caption">{{ packPreview.alt }}</p>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<style src="~/assets/css/product-pdp.css"></style>
