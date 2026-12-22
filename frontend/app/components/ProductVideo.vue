<script setup lang="ts">
const props=defineProps<{item:any}>()
const {t,locale}=useI18n()
const video=ref<HTMLVideoElement|null>(null),root=ref<HTMLElement|null>(null)
const loaded=ref(false),error=ref(false)
let observer:IntersectionObserver|undefined
let disposed=false
async function start(){loaded.value=true;error.value=false;await nextTick();try{await video.value?.play()}catch{if(!disposed)error.value=true}}
function hidden(){if(document.hidden)video.value?.pause()}
onMounted(()=>{observer=new IntersectionObserver(entries=>{if(!entries[0]?.isIntersecting)video.value?.pause()});if(root.value)observer.observe(root.value);document.addEventListener('visibilitychange',hidden)})
onBeforeUnmount(()=>{disposed=true;observer?.disconnect();document.removeEventListener('visibilitychange',hidden);video.value?.pause();video.value?.removeAttribute('src');video.value?.load()})
</script>
<template><figure ref="root" class="my-8 overflow-hidden rounded-2xl border border-[var(--line)] bg-[var(--surface)]" data-testid="product-video"><div class="relative aspect-video bg-[var(--bg-soft)]"><video v-if="loaded" ref="video" :src="item.path" :poster="item.poster" controls playsinline preload="none" class="h-full w-full object-contain" :aria-label="item.alt[locale]" @error="error=true" /><button v-else class="relative h-full w-full" type="button" @click="start"><img :src="item.poster" :alt="item.alt[locale]" width="1280" height="720" loading="lazy" decoding="async" class="h-full w-full object-cover" /><span class="absolute inset-0 grid place-items-center"><span class="btn btn-primary">▶ {{t('media.play')}}</span></span></button></div><figcaption class="p-4 text-sm space-y-2"><p>{{item.alt[locale]}}</p><p v-if="item.classification==='illustrative'" class="text-[var(--muted)]">{{t('media.illustrative')}}</p><p class="text-xs text-[var(--muted)]" dir="auto">{{t('media.credit')}}: {{item.credited_to}} · {{item.license}} · {{item.source}}</p><p v-if="error" role="alert">{{t('media.playHelp')}}</p></figcaption></figure></template>
