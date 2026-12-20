<script setup lang="ts">
const { t } = useI18n()
const { request } = useApi()
const { data: page } = await useLocaleAsyncData("about", (loc) => request<any>("/api/v1/pages/about", { query: { locale: loc } }).catch(() => null))
useSeoMeta({ title: () => t("about.title"), description: () => page.value?.body })
</script>

<template>
  <div>
    <section class="relative py-28">
      <img src="/media/home/heritage.jpg.webp" alt="" class="absolute inset-0 h-full w-full object-cover" />
      <div class="absolute inset-0 bg-[#1a1410]/60" />
      <div class="container-page relative text-cream-50">
        <p class="section-kicker text-gold-200">{{ t('about.kicker') }}</p>
        <h1 class="mt-4 font-display">{{ page?.title || t('about.title') }}</h1>
      </div>
    </section>
    <section class="container-page max-w-3xl py-20 text-lg leading-relaxed">{{ page?.body }}</section>
  </div>
</template>
