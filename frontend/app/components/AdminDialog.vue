<script setup lang="ts">
const props=defineProps<{ open: boolean; title: string }>()
const emit = defineEmits<{ close: [] }>()
const { t } = useI18n()
const dialog=ref<HTMLElement|null>(null),titleId=useId()
let previous:HTMLElement|null=null
function keys(event:KeyboardEvent){
  if(!props.open||!dialog.value)return
  if(event.key==='Escape'){event.preventDefault();emit('close');return}
  if(event.key!=='Tab')return
  const focusable=Array.from(dialog.value.querySelectorAll<HTMLElement>('button:not([disabled]),a[href],input:not([disabled]),select:not([disabled]),textarea:not([disabled]),[tabindex="0"]')).filter(node=>node.getClientRects().length)
  const first=focusable[0],last=focusable.at(-1)
  if(!first){event.preventDefault();dialog.value.focus();return}
  if(event.shiftKey&&(document.activeElement===first||!dialog.value.contains(document.activeElement))){event.preventDefault();last?.focus()}
  else if(!event.shiftKey&&(document.activeElement===last||!dialog.value.contains(document.activeElement))){event.preventDefault();first.focus()}
}
watch(()=>props.open,async open=>{
  if(!import.meta.client)return
  if(open){previous=document.activeElement as HTMLElement;await nextTick();dialog.value?.focus();document.addEventListener('keydown',keys)}
  else{document.removeEventListener('keydown',keys);if(previous?.isConnected)previous.focus()}
},{immediate:true,flush:'post'})
onBeforeUnmount(()=>{document.removeEventListener('keydown',keys);if(props.open&&previous?.isConnected)previous.focus()})
</script>

<template>
  <div v-if="open" class="admin-overlay" data-testid="admin-dialog-overlay" @click.self="emit('close')">
    <article ref="dialog" tabindex="-1" :aria-labelledby="titleId" class="card max-h-[90svh] w-full max-w-2xl overflow-y-auto p-6" role="dialog" aria-modal="true" data-testid="admin-dialog">
      <div class="flex items-start justify-between gap-3">
        <h2 :id="titleId" class="font-display text-2xl">{{ title }}</h2>
        <button type="button" class="btn btn-ghost !px-3 !py-1" @click="emit('close')">{{ t('actions.close') }}</button>
      </div>
      <div class="mt-5">
        <slot />
      </div>
    </article>
  </div>
</template>
