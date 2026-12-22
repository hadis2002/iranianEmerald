<script setup lang="ts">
import type {LocalAudioTrack,Room} from 'livekit-client'
const props=defineProps<{roomId:string}>()
const {t}=useI18n(),{request}=useApi(),{user}=useAuth()
const route=useRoute(),config=useRuntimeConfig()
const audioRoot=ref<HTMLElement|null>(null)
const active=ref(false),joining=ref(false),muted=ref(false),ready=ref(false),secure=ref(true)
const phase=ref('idle'),errorCode=ref(''),playbackBlocked=ref(false)
const devices=ref<MediaDeviceInfo[]>([]),selectedDevice=ref('')
const people=ref<{id:string,side:string,local:boolean,muted:boolean,speaking:boolean,level:number,quality:string}[]>([])
const remoteCount=computed(()=>people.value.filter(person=>!person.local).length)
const previewUrl=computed(()=>{try{const url=new URL(String(config.public.voicePreviewUrl));if(url.protocol!=='https:')return '';url.pathname=route.path;return url.href}catch{return ''}})
let call:Room|null=null,microphone:LocalAudioTrack|null=null,disposed=false,epoch=0
let meter:ReturnType<typeof setInterval>|undefined
async function refreshDevices(){try{devices.value=(await navigator.mediaDevices.enumerateDevices()).filter(device=>device.kind==='audioinput')}catch{/* Capture errors have separate permission guidance. */}}
function updatePeople(){
  if(!call){people.value=[];return}
  people.value=[call.localParticipant,...call.remoteParticipants.values()].map(participant=>{
    const local=participant===call?.localParticipant
    let side=local?(user.value?.role==='admin'?'seller':'buyer'):(user.value?.role==='admin'?'buyer':'seller')
    try{const metadata=JSON.parse(participant.metadata||'{}');if(['buyer','seller'].includes(metadata.role))side=metadata.role}catch{/* Metadata never becomes HTML. */}
    return {id:participant.identity,side,local,muted:!participant.isMicrophoneEnabled,speaking:participant.isSpeaking,level:Math.max(0,Math.min(1,participant.audioLevel||0)),quality:String(participant.connectionQuality||'unknown')}
  })
}
async function leave(){
  ++epoch
  const previous=call;call=null
  microphone?.stop();microphone=null
  active.value=false;joining.value=false;phase.value='idle';people.value=[];playbackBlocked.value=false
  if(meter)clearInterval(meter)
  audioRoot.value?.replaceChildren()
  await previous?.disconnect()
}
function captureError(error:any){
  if(['NotAllowedError','PermissionDeniedError','SecurityError'].includes(error?.name))return 'permission'
  if(['NotFoundError','DevicesNotFoundError','OverconstrainedError'].includes(error?.name))return 'noDevice'
  if(['NotReadableError','TrackStartError','AbortError'].includes(error?.name))return 'deviceBusy'
  return 'microphoneFailed'
}
async function enablePlayback(){
  try{await call?.startAudio();await Promise.all([...audioRoot.value?.querySelectorAll('audio')||[]].map(element=>element.play()));playbackBlocked.value=false}
  catch{playbackBlocked.value=true}
}
async function join(){
  if(joining.value||active.value||!ready.value)return
  errorCode.value=''
  if(!window.isSecureContext||!navigator.mediaDevices?.getUserMedia){secure.value=false;errorCode.value='secure';return}
  const attempt=++epoch
  joining.value=true;phase.value='permission'
  let track:LocalAudioTrack|null=null,current:Room|null=null
  try{
    const {Room,RoomEvent,Track,createLocalAudioTrack}=await import('livekit-client')
    track=await createLocalAudioTrack({deviceId:selectedDevice.value||undefined,echoCancellation:true,noiseSuppression:true,autoGainControl:true})
    if(disposed||attempt!==epoch){track.stop();return}
    microphone=track;selectedDevice.value=track.mediaStreamTrack.getSettings().deviceId||selectedDevice.value
    void refreshDevices();phase.value='grant'
    const grant=await request<{url:string,token:string}>('/api/v1/negotiations/'+props.roomId+'/voice',{method:'POST'})
    if(disposed||attempt!==epoch){track.stop();return}
    const endpoint=new URL(grant.url)
    if((location.protocol==='https:'&&endpoint.protocol!=='wss:')||(!['localhost','127.0.0.1','[::1]'].includes(location.hostname)&&['localhost','127.0.0.1','[::1]'].includes(endpoint.hostname))){errorCode.value='endpoint';throw new Error('invalid_endpoint')}
    phase.value='connecting';current=new Room({adaptiveStream:true,dynacast:true});call=current
    const room=current
    room.on(RoomEvent.TrackSubscribed,remote=>{
      if(remote.kind!==Track.Kind.Audio||call!==room||disposed)return
      const element=remote.attach();element.setAttribute('playsinline','');element.setAttribute('data-testid','remote-voice-audio')
      element.autoplay=true;element.muted=false;element.volume=1;audioRoot.value?.append(element)
      void element.play().catch(()=>{playbackBlocked.value=true});updatePeople()
    })
    room.on(RoomEvent.TrackUnsubscribed,remote=>{remote.detach().forEach(element=>element.remove());updatePeople()})
    for(const event of [RoomEvent.ParticipantConnected,RoomEvent.ParticipantDisconnected,RoomEvent.TrackMuted,RoomEvent.TrackUnmuted,RoomEvent.LocalTrackPublished,RoomEvent.LocalTrackUnpublished,RoomEvent.ActiveSpeakersChanged,RoomEvent.ConnectionQualityChanged])room.on(event,updatePeople)
    room.on(RoomEvent.MediaDevicesChanged,()=>{void refreshDevices()})
    room.on(RoomEvent.AudioPlaybackStatusChanged,()=>{playbackBlocked.value=!room.canPlaybackAudio})
    room.on(RoomEvent.Reconnecting,()=>{if(call===room)phase.value='reconnecting'})
    room.on(RoomEvent.SignalReconnecting,()=>{if(call===room)phase.value='reconnecting'})
    room.on(RoomEvent.Reconnected,()=>{if(call===room){phase.value='connected';updatePeople();void enablePlayback()}})
    room.on(RoomEvent.Disconnected,()=>{if(call===room){errorCode.value='disconnected';void leave()}})
    await room.connect(grant.url,grant.token,{autoSubscribe:true})
    if(disposed||attempt!==epoch){track.stop();await room.disconnect();return}
    phase.value='publishing';await room.localParticipant.publishTrack(track,{source:Track.Source.Microphone})
    if(disposed||attempt!==epoch){track.stop();await room.disconnect();return}
    active.value=true;muted.value=false;phase.value='connected';updatePeople();meter=setInterval(updatePeople,250)
    await enablePlayback()
  }catch(error:any){
    if(attempt!==epoch||disposed){track?.stop();if(current&&current!==call)await current.disconnect();return}
    if(!errorCode.value)errorCode.value=phase.value==='permission'?captureError(error):phase.value==='grant'?(error?.status===401?'authentication':'service'):phase.value==='publishing'?'publishFailed':'network'
    const code=errorCode.value;await leave();errorCode.value=code
  }finally{if(attempt===epoch)joining.value=false}
}
async function toggleMute(){
  if(!microphone)return
  try{await (muted.value?microphone.unmute():microphone.mute());muted.value=microphone.isMuted;updatePeople()}
  catch(error){errorCode.value=captureError(error)}
}
async function selectDevice(){
  errorCode.value='';if(!call)return
  try{await call.switchActiveDevice('audioinput',selectedDevice.value||'default',!!selectedDevice.value)}
  catch(error){errorCode.value=captureError(error);selectedDevice.value=microphone?.mediaStreamTrack.getSettings().deviceId||''}
}
onMounted(()=>{secure.value=window.isSecureContext&&!!navigator.mediaDevices?.getUserMedia;ready.value=true;if(!secure.value)errorCode.value='secure';else void refreshDevices()})
onBeforeUnmount(()=>{disposed=true;void leave()})
</script>
<template>
  <section class="card p-5 sm:p-6 space-y-4" aria-labelledby="voice-title" data-testid="voice-room" :data-voice-state="phase">
    <header class="flex flex-wrap items-start justify-between gap-3"><div><h2 id="voice-title" class="font-display text-xl">{{t('neg.call')}}</h2><p class="mt-2 text-sm text-[var(--muted)]">{{t('neg.recordingOff')}}</p></div><span class="rounded-full border border-[var(--line)] px-3 py-1 text-xs" role="status">{{t('voice.state.'+phase)}}</span></header>
    <p v-if="active" class="text-sm" role="status">{{phase==='reconnecting'?t('voice.reconnectingHint'):remoteCount?t('neg.inCall'):t('neg.waiting')}}</p>
    <div v-if="people.length" class="grid gap-3 sm:grid-cols-2">
      <article v-for="person in people" :key="person.id" class="rounded-xl border p-4 transition-colors motion-reduce:transition-none" :class="person.speaking&&!person.muted?'border-[var(--gold)] bg-[var(--bg-soft)]':'border-[var(--line)]'" data-testid="voice-participant" :data-local="person.local" :data-muted="person.muted" :data-speaking="person.speaking&&!person.muted">
        <div class="flex items-center justify-between gap-3"><strong class="text-sm">{{t('neg.'+person.side)}} <span v-if="person.local" class="font-normal text-[var(--muted)]">({{t('voice.you')}})</span></strong><span class="text-xs">{{t(person.muted?'voice.micOff':person.speaking?'voice.speaking':'voice.listening')}}</span></div>
        <div class="mt-3 h-1.5 overflow-hidden rounded-full bg-[var(--line)]" aria-hidden="true"><div class="h-full bg-[var(--gold)] transition-[width] motion-reduce:transition-none" :style="{width:(person.muted?0:Math.min(100,person.level*300))+'%'}" /></div>
        <p v-if="['poor','lost'].includes(person.quality)" class="mt-2 text-xs text-[var(--muted)]">{{t('voice.weakNetwork')}}</p>
      </article>
    </div>
    <label class="block max-w-lg text-sm">{{t('voice.device')}}<select v-model="selectedDevice" class="field mt-2" :disabled="joining||!secure" data-testid="voice-device" @change="selectDevice"><option value="">{{t('voice.defaultDevice')}}</option><option v-for="(device,index) in devices" :key="device.deviceId||index" :value="device.deviceId">{{device.label||t('voice.deviceNumber',{number:index+1})}}</option></select></label>
    <div class="flex flex-wrap gap-2"><button v-if="!active&&!joining" type="button" class="btn btn-primary" :disabled="!ready||!secure" @click="join">{{t('neg.joinVoice')}}</button><button v-if="joining" type="button" class="btn btn-ghost" @click="leave">{{t('voice.cancelJoin')}}</button><template v-if="active"><button type="button" class="btn btn-ghost" :aria-pressed="muted" :disabled="phase==='reconnecting'" @click="toggleMute">{{t(muted?'neg.unmute':'neg.mute')}}</button><button type="button" class="btn btn-ghost" @click="leave">{{t('neg.leave')}}</button></template><button v-if="playbackBlocked&&active" type="button" class="btn btn-primary" @click="enablePlayback">{{t('neg.playVoice')}}</button></div>
    <p v-if="playbackBlocked&&active" class="text-sm">{{t('voice.playbackHint')}}</p>
    <div v-if="errorCode" class="rounded-xl border border-[var(--line)] bg-[var(--bg-soft)] p-4 text-sm" role="alert" :data-voice-error="errorCode"><p>{{t('voice.errors.'+errorCode)}}</p><a v-if="previewUrl&&['secure','network','endpoint'].includes(errorCode)" :href="previewUrl" class="mt-3 inline-block underline">{{t('voice.openSecure')}}</a></div>
    <details class="text-xs text-[var(--muted)]"><summary class="cursor-pointer">{{t('voice.help')}}</summary><p class="mt-2 leading-6">{{t('voice.permissionHelp')}}</p></details>
    <div ref="audioRoot" data-testid="voice-audio-output" />
  </section>
</template>
