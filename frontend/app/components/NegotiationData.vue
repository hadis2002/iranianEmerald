<script setup lang="ts">
const props=defineProps<{roomId:string,revision:number}>()
const emit=defineEmits<{changed:[]}>()
const {t,locale}=useI18n(),{request}=useApi(),alerts=useAlert()
const kind=ref('copy'),note=ref(''),busy=ref(false),error=ref(''),result=ref<any>(null),clientId=ref('')
watch([kind,note],()=>{clientId.value='';result.value=null})
async function submit(){
  if(busy.value)return
  if(kind.value==='erasure'&&!await alerts.confirm(t('roomData.confirmErasure')))return
  busy.value=true;error.value='';clientId.value||=createRequestId().replaceAll('-','')
  try{result.value=await request('/api/v1/negotiations/'+props.roomId+'/data-requests',{method:'POST',body:{revision:props.revision,client_id:clientId.value,kind:kind.value,note:note.value,locale:locale.value}});emit('changed')}
  catch(errorValue:any){error.value=t(errorValue.code==='conflict'?'errors.conflict':'errors.offline');emit('changed')}
  finally{busy.value=false}
}
</script>
<template><section class="card p-5 sm:p-6 space-y-4" data-testid="room-data"><h2 class="font-display text-xl">{{t('roomData.title')}}</h2><p class="text-sm leading-7 text-[var(--muted)]">{{t('roomData.policy')}}</p><p class="text-sm leading-7 text-[var(--muted)]">{{t('roomData.retention')}}</p><details><summary class="cursor-pointer text-sm">{{t('roomData.request')}}</summary><form class="mt-4 grid gap-3" @submit.prevent="submit"><label>{{t('roomData.kind')}}<select v-model="kind" class="field"><option v-for="value in ['copy','correction','erasure']" :key="value" :value="value">{{t('roomData.'+value)}}</option></select></label><label>{{t('roomData.note')}}<textarea v-model="note" class="field" rows="3" minlength="4" maxlength="2000" required /></label><p class="text-xs text-[var(--muted)]">{{t('roomData.review')}}</p><p v-if="error" role="alert">{{error}}</p><NuxtLinkLocale v-if="result" :to="'/tickets/'+result.id" class="underline">{{t('roomData.tracking')}} · {{result.ticket_number}}</NuxtLinkLocale><button v-else class="btn btn-ghost" :disabled="busy">{{t('roomData.submit')}}</button></form></details></section></template>
