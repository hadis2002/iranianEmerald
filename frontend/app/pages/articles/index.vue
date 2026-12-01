<script setup lang="ts">
const { t, locale } = useI18n()
const { request } = useApi()
const { data: articles } = await useLocaleAsyncData("articles", (loc) => request<any[]>("/api/v1/articles", { query: { locale: loc } }).catch(() => []))
useSeoMeta({ title: () => t("articles.title") })
</script>

<template>
  <div class="container-page py-16">
    <h1 class="font-display">{{ t('articles.title') }}</h1>
    <p v-if="!articles?.length" class="mt-8">{{ t('articles.empty') }}</p>
    <div class="mt-10 grid gap-6 min-[600px]:grid-cols-2 xl:grid-cols-3">
      <NuxtLinkLocale v-for="article in articles || []" :key="article.slug" :to="`/articles/${article.slug}`" class="card overflow-hidden">
        <img :src="article.cover_image" :alt="article.title" class="h-44 w-full object-cover" />
        <div class="p-5">
          <h2 class="font-display text-2xl">{{ article.title }}</h2>
          <p class="mt-2 text-sm text-[var(--muted)]">{{ article.excerpt }}</p>
        </div>
      </NuxtLinkLocale>
    </div>
  </div>
</template>
