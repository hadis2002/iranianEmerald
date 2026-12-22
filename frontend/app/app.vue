<script setup lang="ts">
const { locale, locales, t } = useI18n()
const colorMode = useColorMode()
const route = useRoute()
const privatePage = computed(() => /\/(admin|orders|invoices|agreement|packing|account|checkout|tickets|negotiations|cart|login|register|notifications|track-order|reset-password|forgot-password|auth|quotes|request)(\/|$)/.test(route.path))
useSeoMeta({ robots: () => privatePage.value ? "noindex,nofollow" : "index,follow" })

const dir = computed(() => {
  const current = (locales.value as { code: string; dir?: string }[]).find((l) => l.code === locale.value)
  return current?.dir || "ltr"
})

useHead({
  link: computed(()=>[{rel:'preload',as:'font',type:'font/woff2',crossorigin:'anonymous' as const,href:'/fonts/'+(locale.value==='fa'?'font-9':locale.value==='ar'?'font-5':'font-1')+'.woff2'}]),
  htmlAttrs: {
    lang: locale,
    dir,
    class: computed(() => (colorMode.value === "dark" ? "dark" : "light")),
  },
  titleTemplate: (titleChunk) => (titleChunk ? `${titleChunk} · ${t("brand.name")}` : t("brand.name")),
})
</script>

<template>
  <NuxtLayout>
    <NuxtPage />
  </NuxtLayout>
</template>
