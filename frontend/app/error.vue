<script setup lang="ts">
const { t } = useI18n()
const props = defineProps<{ error: { statusCode?: number } }>()
</script>

<template>
  <div class="container-page py-24 text-center">
    <h1 class="font-display text-5xl">{{ props.error?.statusCode === 404 ? t('errors.notFound') : t('errors.generic') }}</h1>
    <NuxtLinkLocale to="/" class="btn btn-primary mt-8">{{ t('nav.home') }}</NuxtLinkLocale>
  </div>
</template>
