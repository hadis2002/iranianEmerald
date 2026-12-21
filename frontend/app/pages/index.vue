<script setup lang="ts">
const { t } = useI18n()
const loc = useLocLabel()
const { request } = useApi()
const { data: home } = await useLocaleAsyncData("homepage", (code) =>
  request<any[]>("/api/v1/cms/homepage", { query: { locale: code } }).catch(() => [])
)
const { data: product } = await useLocaleAsyncData("home-product", (code) =>
  request<any>("/api/v1/products/damghan-baklava", { query: { locale: code } }).catch(() => null)
)
const { data: articles } = await useLocaleAsyncData("home-articles", (code) =>
  request<any[]>("/api/v1/articles", { query: { locale: code } }).catch(() => [])
)
const { data: faqs } = await useLocaleAsyncData("home-faq", (code) =>
  request<any[]>("/api/v1/faq", { query: { locale: code } }).catch(() => [])
)

const hero = computed(() => home.value?.find((s) => s.key === "hero"))
const ingredients = computed(() => (product.value?.ingredients || []).slice(0, 8))

useSeoMeta({
  title: () => t("meta.homeTitle"),
  description: () => t("meta.homeDescription"),
  ogTitle: () => t("meta.homeTitle"),
  ogDescription: () => t("meta.homeDescription"),
  ogImage: "/media/home/hero.jpg.webp",
})

const siteUrl = useRuntimeConfig().public.siteUrl
const orgSchema = computed(() =>
  JSON.stringify({
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Organization",
        name: t("brand.name"),
        url: siteUrl,
        logo: `${siteUrl}/brand-mark.svg`,
      },
      {
        "@type": "WebSite",
        name: t("brand.name"),
        url: siteUrl,
        inLanguage: ["fa", "en", "ar", "tr"],
      },
    ],
  }),
)
useHead({
  script: computed(() => [
    {
      type: "application/ld+json",
      innerHTML: orgSchema.value,
    },
  ]),
})
</script>

<template>
  <div>
    <section class="relative min-h-[min(88svh,52rem)] overflow-hidden">
      <img src="/media/home/hero.jpg.webp" :alt="t('brand.product')" class="absolute inset-0 h-full w-full object-cover" />
      <div class="absolute inset-0 bg-gradient-to-t from-[#1a1410]/80 via-[#1a1410]/35 to-transparent" />
      <div class="container-page relative z-10 flex min-h-[min(88svh,52rem)] flex-col justify-end pb-12 pt-24 text-cream-50 sm:pb-16 sm:pt-32">
        <p class="section-kicker text-gold-200">{{ loc(hero?.content?.kicker) || t('hero.kicker') }}</p>
        <h1 class="mt-4 max-w-3xl font-display leading-[0.95] xl:max-w-4xl">{{ loc(hero?.content?.title) || t('hero.title') }}</h1>
        <p class="mt-6 max-w-xl text-lg text-cream-200">{{ loc(hero?.content?.subtitle) || t('hero.subtitle') }}</p>
        <div class="mt-8 flex flex-wrap gap-3">
          <NuxtLinkLocale to="/shop" class="btn btn-primary">{{ t('hero.primary') }}</NuxtLinkLocale>
          <NuxtLinkLocale to="/about" class="btn btn-ghost text-cream-50">{{ t('hero.secondary') }}</NuxtLinkLocale>
          <NuxtLinkLocale to="/wholesale" class="btn btn-ghost text-cream-50">{{ t('nav.wholesale') }}</NuxtLinkLocale>
          <NuxtLinkLocale to="/export" class="btn btn-ghost text-cream-50">{{ t('nav.export') }}</NuxtLinkLocale>
        </div>
      </div>
    </section>
    <PurchaseEntry />
    <section class="container-page grid items-center gap-8 section-y lg:grid-cols-2 lg:gap-12 xl:gap-16">
      <img src="/media/product/baklava-detail.jpg.webp" :alt="t('brand.product')" class="media-cover rounded-[2rem] shadow-soft" />
      <div>
        <p class="section-kicker">{{ t('home.featuredKicker') }}</p>
        <h2 class="mt-3 font-display">{{ t('home.featuredTitle') }}</h2>
        <p class="mt-4 text-[var(--muted)]">{{ t('home.featuredBody') }}</p>
        <NuxtLinkLocale to="/product" class="btn btn-primary mt-8">{{ t('actions.shopNow') }}</NuxtLinkLocale>
      </div>
    </section>

    <section class="bg-[var(--bg-soft)] section-y">
      <div class="container-page">
        <h2 class="font-display">{{ t('home.whyTitle') }}</h2>
        <div class="mt-10 grid gap-6 min-[600px]:grid-cols-2 xl:grid-cols-4">
          <article v-for="n in 4" :key="n" class="card p-6">
            <div class="diamond mb-4" />
            <h3 class="font-display text-2xl">{{ t(`home.why${n}Title`) }}</h3>
            <p class="mt-2 text-sm text-[var(--muted)]">{{ t(`home.why${n}`) }}</p>
          </article>
        </div>
      </div>
    </section>

    <section class="container-page section-y">
      <h2 class="font-display">{{ t('home.ingredientsTitle') }}</h2>
      <div class="mt-10 grid gap-4 min-[480px]:grid-cols-2 xl:grid-cols-4">
        <article v-for="item in ingredients" :key="item.key" class="overflow-hidden rounded-3xl border" style="border-color: var(--line)">
          <img :src="`/media/ingredients/${item.key}.jpg.webp`" :alt="loc(item.name) || item.name" class="h-40 w-full object-cover" />
          <p class="p-4 font-medium">{{ loc(item.name) || item.name }}</p>
        </article>
      </div>
    </section>

    <section class="relative py-[clamp(4rem,8vw,7rem)]">
      <img src="/media/home/craft.jpg.webp" alt="" class="absolute inset-0 h-full w-full object-cover" />
      <div class="absolute inset-0 bg-[#1a1410]/70" />
      <div class="container-page relative text-cream-50">
        <p class="section-kicker">{{ t('home.craftTitle') }}</p>
        <p class="mt-6 max-w-2xl font-display leading-tight" style="font-size: clamp(1.6rem, 1.15rem + 1.5vw, 2.35rem)">{{ t('home.craftBody') }}</p>
      </div>
    </section>

    <section class="container-page grid items-center gap-8 section-y lg:grid-cols-2 lg:gap-12">
      <div>
        <p class="section-kicker">{{ t('home.heritageTitle') }}</p>
        <h2 class="mt-3 font-display">{{ t('brand.name') }}</h2>
        <p class="mt-4 text-[var(--muted)]">{{ t('home.heritageBody') }}</p>
      </div>
      <img src="/media/home/heritage.jpg.webp" alt="" class="media-cover rounded-[2rem]" />
    </section>

    <section class="bg-[var(--bg-soft)] section-y">
      <div class="container-page">
        <h2 class="font-display">{{ t('home.packagingTitle') }}</h2>
        <p class="mt-3 max-w-xl text-[var(--muted)]">{{ t('home.giftBody') }}</p>
        <div class="mt-10 grid gap-4 min-[600px]:grid-cols-2 lg:grid-cols-3">
          <article v-for="code in ['nowruz', 'gift', 'luxury']" :key="code" class="card overflow-hidden">
            <img :src="`/media/packaging/${code}.jpg.webp`" alt="" class="h-48 w-full object-cover" />
            <p class="p-5 font-display text-2xl">{{ t(`packaging.${code}`) }}</p>
          </article>
        </div>
      </div>
    </section>

    <section class="container-page grid gap-6 section-y lg:grid-cols-2">
      <article class="card p-6 sm:p-10">
        <p class="section-kicker">{{ t('home.wholesaleTitle') }}</p>
        <p class="mt-4 text-[var(--muted)]">{{ t('home.wholesaleBody') }}</p>
        <NuxtLinkLocale to="/wholesale" class="btn btn-primary mt-8">{{ t('actions.wholesale') }}</NuxtLinkLocale>
      </article>
      <article class="overflow-hidden rounded-[1.5rem] bg-espresso-900 p-6 text-cream-50 sm:p-10">
        <p class="section-kicker text-gold-200">{{ t('home.exportTitle') }}</p>
        <p class="mt-4 text-cream-200">{{ t('home.exportBody') }}</p>
        <NuxtLinkLocale to="/export" class="btn btn-ghost mt-8 border-cream-200/30">{{ t('actions.export') }}</NuxtLinkLocale>
      </article>
    </section>

    <section class="container-page py-8 grid gap-6 min-[480px]:grid-cols-2 xl:grid-cols-4 sm:py-12">
      <p v-for="n in 4" :key="n" class="border-s-2 border-gold-400 ps-4 text-sm">{{ t(`home.stat${n}`) }}</p>
    </section>

    <section class="bg-[var(--bg-soft)] section-y">
      <div class="container-page">
        <h2 class="font-display">{{ t('home.testimonialsTitle') }}</h2>
        <div class="mt-10 grid gap-6 min-[700px]:grid-cols-2 xl:grid-cols-3">
          <blockquote v-for="n in 3" :key="n" class="card p-6">
            <p class="font-display text-2xl leading-snug">“{{ t(`home.t${n}`) }}”</p>
            <footer class="mt-4 text-sm text-[var(--muted)]">{{ t(`home.t${n}n`) }}</footer>
          </blockquote>
        </div>
      </div>
    </section>

    <section class="container-page section-y">
      <h2 class="font-display">{{ t('home.faqTitle') }}</h2>
      <details v-for="item in faqs || []" :key="item.id" class="mt-4 border-b py-4" style="border-color: var(--line)">
        <summary class="cursor-pointer font-medium">{{ item.question }}</summary>
        <p class="mt-2 text-sm text-[var(--muted)]">{{ item.answer }}</p>
      </details>
    </section>

    <section class="container-page pb-24">
      <div class="flex flex-wrap items-end justify-between gap-3">
        <h2 class="font-display">{{ t('home.articlesTitle') }}</h2>
        <NuxtLinkLocale to="/articles" class="link-quiet text-sm">{{ t('actions.view') }}</NuxtLinkLocale>
      </div>
      <div class="mt-8 grid gap-6 min-[600px]:grid-cols-2 xl:grid-cols-3">
        <NuxtLinkLocale v-for="article in articles || []" :key="article.slug" :to="`/articles/${article.slug}`" class="card overflow-hidden">
          <img :src="article.cover_image" :alt="article.title" class="h-44 w-full object-cover" />
          <div class="p-5">
            <h3 class="font-display text-2xl">{{ article.title }}</h3>
            <p class="mt-2 text-sm text-[var(--muted)]">{{ article.excerpt }}</p>
          </div>
        </NuxtLinkLocale>
      </div>
    </section>

    <section class="container-page mb-24 grid gap-10 rounded-[2rem] bg-[var(--bg-soft)] p-6 sm:p-10 md:grid-cols-2">
      <div>
        <h2 class="font-display">{{ t('home.supportTitle') }}</h2>
        <p class="mt-3 text-[var(--muted)]">{{ t('home.supportBody') }}</p>
        <NuxtLinkLocale to="/support" class="btn btn-ghost mt-6">{{ t('nav.support') }}</NuxtLinkLocale>
      </div>
      <div>
        <h2 class="font-display">{{ t('home.finalTitle') }}</h2>
        <p class="mt-3 text-[var(--muted)]">{{ t('home.finalBody') }}</p>
        <NuxtLinkLocale to="/product" class="btn btn-primary mt-6">{{ t('actions.shopNow') }}</NuxtLinkLocale>
      </div>
    </section>
  </div>
</template>
