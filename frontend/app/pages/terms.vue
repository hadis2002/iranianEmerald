<script setup lang="ts">
const { t, locale } = useI18n()
const { request } = useApi()
const route = useRoute()
const { data, error } = await useAsyncData("terms-" + (route.query.version ?? "latest"), () =>
  request<any>("/api/v1/sales/terms",{query:route.query.version ? {version:String(route.query.version)} : {}}))
useSeoMeta({ title: () => t("commerce.terms") })
</script>
<template>
  <section class="container-page py-16 max-w-4xl space-y-6">
    <h1 class="font-display text-4xl">{{ t("commerce.terms") }}</h1>
    <p v-if="error" role="alert">{{ t("errors.offline") }}</p>
    <template v-if="data">
      <p class="text-sm">{{ t("commerce.version") }} {{ data.version }}</p>
      <nav class="flex flex-wrap gap-3">
        <a v-for="(_, key) in data.content.terms[locale]" :key="key" class="underline" :href="'#'+key">{{ t(policyTitle(String(key))) }}</a>
      </nav>
      <article v-for="(body,key) in data.content.terms[locale]" :key="key" :id="String(key)" class="scroll-mt-32 space-y-2 py-4">
        <h2 class="font-display text-2xl">{{ t(policyTitle(String(key))) }}</h2>
        <p class="leading-8 whitespace-pre-wrap break-words">{{ body }}</p>
      </article>
      <FoodFacts :content="data.content" />
      <NuxtLinkLocale to="/support" class="btn btn-primary">{{ t("nav.support") }}</NuxtLinkLocale>
    </template>
  </section>
</template>
