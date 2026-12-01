<script setup lang="ts">
withDefaults(
  defineProps<{
    title: string
    headingId?: string
    showBrand?: boolean
  }>(),
  { headingId: "auth-heading", showBrand: true },
)

const { t } = useI18n()
</script>

<template>
  <header class="auth-brand">
    <div v-if="showBrand" class="auth-mark" aria-hidden="true">
      <img src="/brand-mark.svg" alt="" width="48" height="48" class="auth-logo" />
    </div>
    <p v-if="showBrand" class="section-kicker auth-kicker">{{ t("brand.kicker") }}</p>
    <h1 :id="headingId" class="auth-title font-display">{{ title }}</h1>
    <p v-if="showBrand" class="auth-subtitle">{{ t("brand.name") }}</p>
  </header>
</template>
