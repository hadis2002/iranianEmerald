<script setup lang="ts">
const props=defineProps<{address:string}>()
const {t}=useI18n()
const src=ref('')
const failed=ref(false)
let version=0
let disposed=false
function clear(){if(src.value) URL.revokeObjectURL(src.value);src.value=''}
watch(()=>props.address,async address=>{
  if(import.meta.server) return
  const current=++version
  clear();failed.value=false
  if(!/^[A-Za-z0-9:_-]{8,256}$/.test(address)){failed.value=true;return}
  try{
    const {renderSVG}=await import('uqr')
    if(disposed || current!==version) return
    // Encode the exact frozen receiving address. No network-dependent payment
    // URI, amount conversion, remote QR service or untrusted HTML insertion.
    const svg=renderSVG(address,{ecc:'M',border:4,pixelSize:8,whiteColor:'#ffffff',blackColor:'#000000'})
    src.value=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'}))
  }catch{if(!disposed && current===version) failed.value=true}
},{immediate:true})
onBeforeUnmount(()=>{disposed=true;++version;clear()})
</script>
<template><figure class="grid justify-items-start gap-2 py-3" data-testid="wallet-qr"><img v-if="src" :src="src" :alt="t('walletQr.title')" width="208" height="208" class="rounded-xl bg-white p-2" /><p v-if="failed" class="text-sm" role="status">{{t('walletQr.unavailable')}}</p><figcaption class="max-w-md text-xs text-[var(--muted)]">{{t('walletQr.hint')}}</figcaption></figure></template>
