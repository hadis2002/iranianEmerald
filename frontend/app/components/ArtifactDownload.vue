<script setup lang="ts">
const props=defineProps<{roomId:string,item:any}>()
const {t}=useI18n()
const file=usePrivateDownload()
</script>
<template><span><button type="button" class="btn btn-ghost" :disabled="file.busy.value" @click="file.download('/api/v1/negotiations/'+roomId+'/artifacts/'+item.id+'/export','artifact-v'+item.version+'.json')">{{t('roomData.export')}} · {{t(item.kind==='draft'?'ai.draftTask':'ai.'+item.kind)}} · {{item.version}}</button><span v-if="file.error.value" role="alert" class="block text-sm">{{file.error.value}}</span></span></template>
