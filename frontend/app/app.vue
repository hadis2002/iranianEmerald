<script setup lang="ts">
const { locale, locales, t } = useI18n()
const colorMode = useColorMode()

const dir = computed(() => {
  const current = (locales.value as { code: string; dir?: string }[]).find((l) => l.code === locale.value)
  return current?.dir || "ltr"
})

useHead({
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
