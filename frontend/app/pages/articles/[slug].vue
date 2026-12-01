<script setup lang="ts">
const route = useRoute()
const { request } = useApi()
const { data: article } = await useLocaleAsyncData(`article-${route.params.slug}`, (loc) =>
  request<any>(`/api/v1/articles/${route.params.slug}`, { query: { locale: loc } }).catch(() => null)
)
useSeoMeta({ title: () => article.value?.title, description: () => article.value?.excerpt })
</script>

<template>
  <article class="container-page max-w-3xl py-16" v-if="article">
    <img :src="article.cover_image" :alt="article.title" class="h-48 w-full rounded-[2rem] object-cover sm:h-80" />
    <h1 class="mt-8 font-display text-5xl">{{ article.title }}</h1>
    <p class="mt-8 text-lg leading-relaxed">{{ article.body }}</p>
  </article>
</template>
