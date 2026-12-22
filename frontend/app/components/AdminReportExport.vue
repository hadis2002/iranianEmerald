<script setup lang="ts">
const props=withDefaults(defineProps<{status?:string,q?:string}>(),{status:'',q:''})
const {locale,t}=useI18n()
const start=ref('');const end=ref('')
const file=usePrivateDownload()
</script>
<template><details class="card p-4 mt-5"><summary class="cursor-pointer font-medium">{{ t('report.title') }}</summary><form class="mt-4 flex flex-wrap items-end gap-3" @submit.prevent="file.download('/api/v1/admin/reports/orders.csv','orders-'+locale+'.csv',{language:locale,status:props.status,q:props.q,...(start?{start}:{}),...(end?{end}:{})})"><label>{{ t('report.from') }}<input v-model="start" type="date" class="field" /></label><label>{{ t('report.to') }}<input v-model="end" type="date" :min="start" class="field" /></label><button class="btn btn-ghost" :disabled="file.busy.value">{{ t('report.download') }}</button></form><p class="mt-3 text-xs text-[var(--muted)]">{{ t('report.limit') }}</p><p v-if="file.error.value" role="alert">{{ file.error.value }}</p></details></template>
