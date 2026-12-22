<script setup lang="ts">
const props=defineProps<{orderId:string}>()
const {request}=useApi()
const {addReviewed}=useCart()
const {t}=useI18n()
const localePath=useLocalePath()
const busy=ref(false)
const error=ref('')
async function start() {
  if(busy.value) return
  busy.value=true;error.value=''
  try {
    const draft=await request<any>('/api/v1/orders/'+props.orderId+'/reorder')
    if(!draft.review) {await addReviewed(draft.items);await navigateTo(localePath('/cart'))}
    else await navigateTo(localePath({path:draft.channel==='export'?'/export/request':'/wholesale/request',query:{country:draft.country,reorder:props.orderId,...(draft.channel==='retail'?{channel:'retail'}:{})}}))
  } catch {error.value=t('repeat.failed')}
  finally {busy.value=false}
}
</script>
<template><div class="space-y-2"><button class="btn btn-ghost" :disabled="busy" @click="start">{{ t('repeat.start') }}</button><p class="text-xs text-[var(--muted)]">{{ t('repeat.review') }}</p><p v-if="error" role="alert" class="text-sm">{{ error }}</p></div></template>
