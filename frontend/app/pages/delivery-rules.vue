<script setup lang="ts">
import {deliveryRules} from '~/utils/deliveryRules'
const {t}=useI18n()
useSeoMeta({title:()=>t('delivery.title'),description:()=>t('delivery.intro')})
</script>
<template><section class="container-page py-12 sm:py-16"><div class="mx-auto max-w-3xl"><h1 class="font-display text-4xl">{{t('delivery.title')}}</h1><p class="my-6 text-[var(--muted)]">{{t('delivery.intro')}}</p><div class="grid gap-4"><IncotermGuide v-for="(_,rule) in deliveryRules" :key="rule" :rule="rule" /></div></div></section></template>
