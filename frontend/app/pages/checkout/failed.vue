<script setup lang="ts">
const { t } = useI18n()
</script>

<template>
  <div class="container-page py-24 text-center">
    <h1 class="font-display text-5xl">{{ t('checkout.failed') }}</h1>
    <p class="mt-4 text-[var(--muted)]">{{ t('checkout.failedHint') }}</p>
    <NuxtLinkLocale to="/checkout" class="btn btn-primary mt-8">{{ t('actions.retry') }}</NuxtLinkLocale>
  </div>
</template>
