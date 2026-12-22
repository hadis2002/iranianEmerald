<script setup lang="ts">
const props = defineProps<{room:any,messages:any[],seller:boolean}>()
const emit = defineEmits<{changed:[]}>()
const { t } = useI18n()
const { request,upload } = useApi()
const audioDownload=usePrivateDownload('ai.unavailable')
const source = ref('')
const dirty = ref(false)
const kind = ref('summary')
const language = ref('auto')
const processing = ref(false)
const recording = ref(false)
const busy = ref(false)
const error = ref('')
const jobs = ref<any[]>([])
const artifacts = ref<any[]>([])
const more = ref(false)
const page = ref(1)
const historyRevision=ref(0)
const editing = ref<any>(null)
const edited = ref('')
const comparing = ref<any>(null)
const previous = ref<any>(null)
const activeRecording = ref(false)
const recorded = ref<Blob | null>(null)
const audioUrl = ref('')
const base = computed(() => '/api/v1/negotiations/'+props.room.id)
const both = computed(() => ['buyer','seller'].every(side => props.room.consents?.[side]?.processing))
const mayRecord = computed(() => both.value && ['buyer','seller'].every(side => props.room.consents?.[side]?.recording))
let timer: ReturnType<typeof setInterval> | undefined
let stopTimer: ReturnType<typeof setTimeout> | undefined
let recorder: MediaRecorder | null = null
let stream: MediaStream | null = null
let disposed = false
function content(item:any) {
  if(item.provenance==='human') return {content:item.content,uncertain:true}
  try { const parsed=JSON.parse(item.content); return parsed && typeof parsed==='object' && typeof parsed.content==='string' ? parsed : {content:item.content,uncertain:true} }
  catch { return {content:item.content,uncertain:true} }
}
function label(value:string) { return t('ai.'+(value==='draft' ? 'draftTask' : value)) }
function mayEdit(item:any) { return !artifacts.value.some(row => row.provenance==='human' && row.source_id===item.id) }
async function compare(item:any) {
  try { previous.value=await request<any>(base.value+'/artifacts/'+item.source_id); comparing.value=item }
  catch { error.value=t('ai.unavailable') }
}
watch(() => props.messages, messages => { if (!dirty.value) source.value = messages.map(m => m.body).join('\n').slice(-24000) },{immediate:true,deep:true})
watch(() => props.room.consents, consents => {
  const own=consents?.[props.seller?'seller':'buyer']; processing.value=!!own?.processing; recording.value=!!own?.recording
  if (!mayRecord.value) { recorded.value=null; if(recorder?.state==='recording') recorder.stop(); stream?.getTracks().forEach(track=>track.stop()) }
},{immediate:true,deep:true})
async function load(append=false) {
  try {
    const data=await request<any>(base.value+'/collaboration',{query:{page:String(page.value)}})
    if(disposed) return
    historyRevision.value=Math.max(historyRevision.value,data.revision || 0)
    jobs.value=data.jobs; more.value=data.more
    artifacts.value=append ? [...artifacts.value,...data.artifacts] : data.artifacts
  } catch { error.value=t('errors.offline') }
}
async function act(path:string,body:any={},form?:FormData) {
  if(busy.value) return null
  busy.value=true; error.value=''
  try {
    if(form) form.set('revision',String(Math.max(props.room.revision,historyRevision.value)))
    const data=form ? await upload<any>(base.value+path,form) : await request<any>(base.value+path,{method:'POST',body:{revision:Math.max(props.room.revision,historyRevision.value),...body}})
    emit('changed'); page.value=1; await load(); return data
  } catch(e:any) { error.value=t(e.code==='conflict'?'errors.conflict':e.code==='forbidden'?'ai.needed':'ai.unavailable'); emit('changed'); return null }
  finally { busy.value=false }
}
async function run() { await act('/jobs',{kind:kind.value,source_text:source.value,language:language.value}) }
async function saveEdit() { if(await act('/artifacts',{source_id:editing.value.id,content:edited.value,language:editing.value.language})) editing.value=null }
async function record() {
  if(!mayRecord.value || activeRecording.value) return
  error.value=''; recorded.value=null
  try {
    stream=await navigator.mediaDevices.getUserMedia({audio:true})
    if(disposed || !mayRecord.value) { stream.getTracks().forEach(track=>track.stop()); return }
    const mime=['audio/webm;codecs=opus','audio/ogg;codecs=opus','audio/mp4'].find(type=>MediaRecorder.isTypeSupported(type))
    recorder=new MediaRecorder(stream,mime?{mimeType:mime}:undefined)
    const chunks:Blob[]=[]; let bytes=0; let oversized=false
    recorder.ondataavailable=event => { if(event.data.size) {bytes+=event.data.size; if(bytes>8*1024*1024){oversized=true; error.value=t('ai.audioTooLarge'); if(recorder?.state==='recording') recorder.stop()} else chunks.push(event.data)} }
    recorder.onstop=() => {
      activeRecording.value=false; stream?.getTracks().forEach(track=>track.stop()); if(stopTimer) clearTimeout(stopTimer)
      if(!oversized && mayRecord.value && !disposed) recorded.value=new Blob(chunks,{type:recorder?.mimeType || 'audio/webm'})
    }
    recorder.start(1000); activeRecording.value=true; stopTimer=setTimeout(()=>{if(recorder?.state==='recording') recorder.stop()},180000)
  } catch { stream?.getTracks().forEach(track=>track.stop()); error.value=t('ai.microphone') }
}
async function sendAudio() {
  if(!recorded.value || !mayRecord.value) return
  const form=new FormData(); form.set('revision',String(props.room.revision)); form.set('language',language.value)
  form.set('file',recorded.value,'voice.'+(recorded.value.type.includes('mp4')?'mp4':recorded.value.type.includes('ogg')?'ogg':'webm'))
  if(await act('/audio',{},form)) recorded.value=null
}
async function listen(id:string) {
  try { const data=await request<Blob>(base.value+'/audio/'+id,{responseType:'blob'}); if(audioUrl.value) URL.revokeObjectURL(audioUrl.value); audioUrl.value=URL.createObjectURL(data) }
  catch { error.value=t('ai.unavailable') }
}
onMounted(()=>{void load(); timer=setInterval(()=>{if(jobs.value.some(job=>['queued','running'].includes(job.status))) void load()},4000)})
watch(()=>props.room.revision,()=>{page.value=1; void load()})
onBeforeUnmount(()=>{disposed=true; if(timer) clearInterval(timer); if(stopTimer) clearTimeout(stopTimer); if(recorder?.state==='recording') recorder.stop(); stream?.getTracks().forEach(track=>track.stop()); if(audioUrl.value) URL.revokeObjectURL(audioUrl.value)})
</script>
<template>
  <section class="card p-5 sm:p-6 space-y-5" aria-labelledby="assistant-title" data-testid="neg-assistant">
    <header><h2 id="assistant-title" class="font-display text-2xl">{{ t('ai.title') }}</h2><p class="mt-2 text-sm text-[var(--muted)]">{{ t('ai.draft') }}</p></header>
    <details><summary class="cursor-pointer text-sm">{{ t('ai.consent') }}</summary><form class="mt-4 space-y-3" @submit.prevent="act('/consent',{processing,recording})"><p class="text-sm">{{ t('ai.policy') }}</p><label class="flex items-start gap-2 text-sm"><input v-model="processing" data-testid="ai-consent" type="checkbox" class="mt-1" />{{ t('ai.consent') }}</label><label class="flex items-start gap-2 text-sm"><input v-model="recording" data-testid="ai-recording-consent" type="checkbox" class="mt-1" />{{ t('ai.recording') }}</label><button class="btn btn-ghost" :disabled="busy">{{ t('ai.save') }}</button></form></details>
    <p data-testid="ai-consent-status" :data-buyer-consented="!!room.consents?.buyer?.processing" :data-seller-consented="!!room.consents?.seller?.processing" class="text-sm">{{ t('neg.buyer') }} {{ room.consents?.buyer?.processing ? '☑' : '☐' }} · {{ t('neg.seller') }} {{ room.consents?.seller?.processing ? '☑' : '☐' }}<span v-if="!both" class="block mt-2">{{ t('ai.needed') }}</span></p>
    <form v-if="both" class="grid gap-3 sm:grid-cols-2" @submit.prevent="run"><label>{{ t('ai.task') }}<select v-model="kind" class="field"><option v-for="task in ['summary','translation','extraction','draft']" :key="task" :value="task">{{ label(task) }}</option></select></label><label>{{ t('ai.language') }}<select v-model="language" class="field"><option value="auto">{{ t('ai.original') }}</option><option v-for="loc in ['fa','en','ar','tr']" :key="loc" :value="loc">{{ loc.toUpperCase() }}</option></select></label><label class="sm:col-span-2">{{ t('ai.source') }}<textarea v-model="source" class="field" maxlength="24000" minlength="4" required rows="4" dir="auto" @input="dirty=true" /></label><button class="btn btn-primary sm:col-span-2" :disabled="busy">{{ t('ai.run') }}</button></form>
    <div v-if="mayRecord" class="border-t border-[var(--line)] pt-4 space-y-3"><p class="text-xs text-[var(--muted)]">{{ t('ai.chunk') }}</p><p v-if="activeRecording" role="status">● {{ t('ai.recordingNow') }}</p><div class="flex flex-wrap gap-2"><button v-if="!activeRecording" class="btn btn-ghost" :disabled="busy" @click="record">{{ t('ai.record') }}</button><button v-else class="btn btn-primary" @click="recorder?.stop()">{{ t('ai.stop') }}</button><button v-if="recorded" class="btn btn-primary" :disabled="busy" @click="sendAudio">{{ t('ai.send') }}</button></div></div>
    <p v-if="error" role="alert" class="text-sm">{{ error }}</p>
    <div class="space-y-2" role="status"><p v-for="job in jobs" :key="job.id" class="text-sm">{{ label(job.kind) }} · {{ t('ai.'+job.status) }} <template v-if="job.audio_id && job.status==='succeeded'"><button class="underline" @click="listen(job.audio_id)">{{ t('ai.listen') }}</button> · <button class="underline" :disabled="audioDownload.busy.value" @click="audioDownload.download(base+'/audio/'+job.audio_id,'voice-'+job.audio_id+'.'+job.audio_media)">{{t('roomData.audio')}}</button></template></p><p v-if="audioDownload.error.value" role="alert">{{audioDownload.error.value}}</p><audio v-if="audioUrl" :src="audioUrl" controls preload="none" class="w-full" /></div>
    <article v-for="item in artifacts" :key="item.id" class="border-t border-[var(--line)] pt-4 space-y-3" data-testid="ai-artifact"><header class="text-sm"><strong>{{ label(item.kind) }} · {{ t('ai.version') }} {{ item.version }}</strong><p class="text-xs text-[var(--muted)]">{{ t('ai.author') }} {{ item.author_name }} · {{ t(item.provenance==='human'?'ai.human':'ai.model') }} · <time :datetime="item.created_at">{{ new Intl.DateTimeFormat($i18n.locale,{dateStyle:'medium',timeStyle:'short'}).format(new Date(item.created_at)) }}</time></p></header><p class="text-xs text-[var(--muted)]">{{ t('ai.review') }}</p><p class="whitespace-pre-wrap break-words text-sm" dir="auto">{{ content(item).content }}</p><dl v-if="content(item).terms?.length" class="space-y-2 text-sm"><div v-for="(term,index) in content(item).terms" :key="index"><dt>{{ term.name }} · {{ t('neg.'+(term.state==='needs_review'?'pending':term.state)) }}</dt><dd dir="auto">{{ term.value }}</dd></div></dl><div class="flex flex-wrap gap-2"><button v-if="mayEdit(item)" class="btn btn-ghost" @click="editing=item; edited=content(item).content">{{ t('ai.edit') }}</button><button v-if="item.source_id" class="btn btn-ghost" @click="compare(item)">{{ t('ai.history') }}</button></div></article>
    <details v-if="artifacts.length" class="text-sm"><summary class="cursor-pointer">{{t('roomData.export')}}</summary><div class="mt-3 flex flex-wrap gap-2"><ArtifactDownload v-for="item in artifacts" :key="item.id" :room-id="room.id" :item="item" /></div></details>
    <button v-if="more" class="btn btn-ghost" @click="page++; load(true)">{{ t('ai.more') }}</button>
    <AdminDialog :open="!!editing" :title="t('ai.edit')" @close="editing=null"><form class="space-y-4" @submit.prevent="saveEdit"><textarea v-model="edited" class="field" rows="8" maxlength="32000" required dir="auto" :aria-label="t('ai.edit')" /><p>{{ t('ai.draft') }}</p><button class="btn btn-primary" :disabled="busy">{{ t('actions.submit') }}</button></form></AdminDialog>
    <AdminDialog :open="!!comparing" :title="t('ai.history')" @close="comparing=null"><div v-if="previous && comparing" class="grid gap-5 sm:grid-cols-2"><section v-for="item in [previous,comparing]" :key="item.id"><h3 class="font-semibold">{{ label(item.kind) }} · {{ t('ai.version') }} {{ item.version }}</h3><p class="text-xs text-[var(--muted)]">{{ item.author_name }}</p><p class="mt-3 whitespace-pre-wrap break-words text-sm" dir="auto">{{ content(item).content }}</p></section></div></AdminDialog>
  </section>
</template>
