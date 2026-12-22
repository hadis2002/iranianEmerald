<script setup lang="ts">
import { ingredientPhotoSrc, packagingPhotoSrc } from "~/utils/productVisuals"

const { t, locale } = useI18n()
const { request } = useApi()
const { add } = useCart()
const { show } = useToast()
const { formatStoreMoney:formatMoney } = useFormatMoney()
const loc = useLocLabel()
const localePath = useLocalePath()

const weights = computed(() => {
  const values = retailPacks.value.flatMap(p => [p.min_weight_g, p.max_weight_g])
  return [...new Set([...values, 500, 1000, 1500])].filter(w =>
    retailPacks.value.some(p => w >= p.min_weight_g && w <= p.max_weight_g)
  ).sort((a,b) => a - b)
})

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
const galleryTabs=ref<HTMLElement|null>(null)
const adding = ref(false)

const { data: publication } = usePublication()
const reviewedImages=computed(()=>(publication.value?.content?.media||[]).filter((item:any)=>item.kind==='image'&&item.rights_confirmed===true))
const reviewedVideos=computed(()=>(publication.value?.content?.media||[]).filter((item:any)=>item.kind==='video'&&item.rights_confirmed===true))
const galleryImages = computed(() => {
  if(reviewedImages.value.length)return reviewedImages.value.slice(0,4).map((item:any)=>item.path)
  const fallback = [
    "/media/product/damghan-baklava-gallery-v1.png.webp",
    "/media/product/damghan-baklava-macro-v1.png.webp",
    "/media/product/baklava-box.jpg.webp",
    "/media/product/baklava-detail.jpg.webp",
  ]
  const api = ((product.value?.images as string[] | undefined) ?? [])
    .filter(path => /^\/images\/product\/[a-z0-9-]+\.(png|jpe?g)$/i.test(path))
    .map(path => path.replace("/images/", "/media/") + ".webp")
  return api.length ? api.slice(0,4) : fallback
})

function setGalleryIndex(i: number) {
  activeImage.value = i
}
watch(galleryImages,list=>{activeImage.value=Math.min(activeImage.value,Math.max(0,list.length-1))})
function galleryKey(event:KeyboardEvent,index:number){
  if(!['ArrowLeft','ArrowRight','Home','End'].includes(event.key))return
  event.preventDefault()
  const rtl=['fa','ar'].includes(locale.value),count=galleryImages.value.length
  const next=event.key==='Home'?0:event.key==='End'?count-1:(index+(event.key==='ArrowRight'?(rtl?-1:1):(rtl?1:-1))+count)%count
  activeImage.value=next;nextTick(()=>galleryTabs.value?.querySelectorAll<HTMLButtonElement>('[role=tab]')[next]?.focus())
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
const introDetail = computed(() => product.value?.story || aboutParagraphs.value[1] || "")

const retailPacks = computed(() =>
  packs.value || [],
)

const packsForWeight = computed(() =>
  retailPacks.value.filter((p) => weight.value >= p.min_weight_g && weight.value <= p.max_weight_g),
)
const selectedPack=computed(()=>packsForWeight.value.find(pack=>pack.code===packaging.value))

watch(
  packsForWeight,
  (list) => {
    if (!list.length) { packaging.value = ""; return }
    if (!list.some((p) => p.code === packaging.value)) packaging.value = list[0].code
  },
  { immediate: true },
)

let sequence = 0
watch([weight, quantity, packaging], (_, __, cleanup) => {
  quote.value = null
  const current = ++sequence
  if (import.meta.server) return
  const timer = setTimeout(() => refreshQuote(current), 150)
  cleanup(() => clearTimeout(timer))
}, { immediate: true })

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

async function refreshQuote(current = ++sequence) {
  if (!packaging.value) { error.value = t("errors.validation"); return }
  if (!isValidRetailWeightGrams(weight.value)) {
    quote.value = null
    return
  }
  try {
    const result = await request("/api/v1/pricing/quote", {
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
    if (current !== sequence) return
    quote.value = result
    error.value = ""
  } catch (err: any) {
    if (current !== sequence) return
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
let previewOrigin:HTMLElement|null=null

function openPackPreview(pack: { code: string; title?: string; image?:string|null }) {
  if(import.meta.client)previewOrigin=document.activeElement as HTMLElement
  packPreview.value = {
    src: packagingPhotoSrc(pack.code,pack.image),
    alt: normalizePackText(pack.title) ?? pack.code,
  }
  if (import.meta.client) document.body.style.overflow = "hidden"
  nextTick(() => packPreviewCloseBtn.value?.focus())
}

function closePackPreview() {
  packPreview.value = null
  if (import.meta.client) document.body.style.overflow = ""
  nextTick(()=>previewOrigin?.focus())
}

function onPackPreviewKeydown(e: KeyboardEvent) {
  if(packPreview.value&&e.key==='Tab'){e.preventDefault();packPreviewCloseBtn.value?.focus()}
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
  ogImage: () => reviewedImages.value.find((item:any)=>item.classification==='brand')?.path||'/brand-mark.svg',
})

const siteUrl = useRuntimeConfig().public.siteUrl
const productSchema = computed(() =>
  JSON.stringify({
    "@context": "https://schema.org",
    "@type": "Product",
    name: product.value?.name || t("meta.productTitle"),
    description: product.value?.description || t("meta.productDescription"),
    image: reviewedImages.value.some((item:any)=>item.classification==='brand') ? siteUrl+reviewedImages.value.find((item:any)=>item.classification==='brand').path : undefined,
    brand: { "@type": "Brand", name: t("brand.name") },
  }),
)
useHead({
  script: computed(() => [{ type: "application/ld+json", innerHTML: productSchema.value }]),
})
</script>

<template>
  <section v-if="product" class="product-detail">
    <div class="product-detail__hero">
      <section class="product-media" data-testid="product-gallery" :aria-label="product.name">
        <div id="product-gallery-panel" class="product-media__stage" role="tabpanel" :aria-labelledby="'product-gallery-tab-'+activeImage">
          <Transition name="pdp-fade" mode="out-in">
            <img :key="galleryImages[activeImage]" :src="galleryImages[activeImage]" :srcset="!reviewedImages.length ? galleryImages[activeImage].replace(/\.webp$/,'.mobile.webp')+' 640w, '+galleryImages[activeImage].replace(/\.webp$/,'.medium.webp')+' 960w, '+galleryImages[activeImage]+' 1440w' : undefined" sizes="(max-width: 900px) 100vw, 55vw" :alt="reviewedImages[activeImage]?.alt[locale] || product.name" width="1400" height="1200" fetchpriority="high" decoding="async" />
          </Transition>
          <div class="product-media__veil" aria-hidden="true" />
          <div class="product-media__caption">
            <span>{{ t("brand.name") }}</span>
            <strong>{{ t("product.highlight1") }}</strong>
          </div>
          <span class="product-media__count" dir="ltr">0{{ activeImage + 1 }} / 0{{ galleryImages.length }}</span>
        </div>
        <div ref="galleryTabs" class="product-media__thumbs" role="tablist" :aria-label="product.name">
          <button v-for="(img, i) in galleryImages" :key="img + i" :id="'product-gallery-tab-'+i" type="button" role="tab" aria-controls="product-gallery-panel" :tabindex="activeImage===i?0:-1" :aria-selected="activeImage === i" :class="{ active: activeImage === i }" @click="setGalleryIndex(i)" @keydown="galleryKey($event,i)">
            <img :src="reviewedImages.length?img:img.replace(/\.webp$/, '.thumb.webp')" alt="" width="180" height="180" loading="lazy" decoding="async" />
            <span dir="ltr">0{{ i + 1 }}</span>
          </button>
        </div>
        <p v-if="!reviewedImages.length || reviewedImages[activeImage]?.classification==='illustrative'" class="mt-3 text-xs leading-6 text-[var(--muted)]">{{t('media.illustrative')}}</p>
        <ProductVideo v-for="item in reviewedVideos" :key="item.path" :item="item" />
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
                <span class="product-packages__photo"><img :src="packagingPhotoSrc(pack.code,pack.image)" :alt="normalizePackText(pack.title) ?? pack.code" width="180" height="180" loading="lazy" /></span>
                <span class="product-packages__copy"><strong>{{ normalizePackText(pack.title) }}</strong><small v-if="pack.description">{{ normalizePackText(pack.description) }}</small><b v-if="Number(pack.extra_price)">+ {{ formatMoney(pack.extra_price) }}</b></span>
                <i aria-hidden="true" />
              </button>
            </div>
            <button v-if="selectedPack" type="button" class="btn btn-ghost mt-3 text-sm" @click="openPackPreview(selectedPack)">{{t('product.packagingPreviewZoom')}}</button>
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
          <NuxtLinkLocale class="btn btn-ghost w-full" to="/wholesale/request?channel=retail">{{ t("trade.retail_foreign") }}</NuxtLinkLocale>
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
        <ul><li v-for="item in product.ingredients" :key="item.key"><img :src="ingredientPhotoSrc(item.key)" :srcset="ingredientPhotoSrc(item.key).replace(/\.webp$/,'.thumb.webp')+' 240w, '+ingredientPhotoSrc(item.key).replace(/\.webp$/,'.medium.webp')+' 480w, '+ingredientPhotoSrc(item.key)+' 700w'" sizes="(max-width: 700px) 45vw, 220px" :alt="loc(item.name) || item.name" width="420" height="320" loading="lazy" decoding="async" /><span>{{ loc(item.name) || item.name }}</span></li></ul>
      </section>
    </div>

    <FoodFacts class="container-page my-8" v-if="publication" :content="publication.content" />
    <div class="product-mobile-buy">
      <div v-if="quoteBreakdown"><small>{{ t("cart.total") }}</small><strong>{{ formatMoney(quoteBreakdown.lineTotal, quote.currency) }}</strong></div>
      <button type="button" :disabled="!canAddToCart || adding" @click="goCart">{{ adding ? t("loading") : t("actions.addToCart") }}</button>
    </div>
  </section>

  <Teleport to="body">
    <div v-if="packPreview" class="pdp-pack-lightbox" @click.self="closePackPreview">
      <div class="pdp-pack-lightbox__dialog" role="dialog" aria-modal="true" :aria-label="t('product.packagingPreviewDialog')">
        <button ref="packPreviewCloseBtn" type="button" class="pdp-pack-lightbox__close" :aria-label="t('product.packagingPreviewClose')" @click="closePackPreview">×</button>
        <img :src="packPreview.src" :alt="packPreview.alt" class="pdp-pack-lightbox__img" decoding="async" />
        <p class="pdp-pack-lightbox__caption">{{ packPreview.alt }}</p>
      </div>
    </div>
  </Teleport>


</template>

<style src="~/assets/css/product-pdp.css"></style>
