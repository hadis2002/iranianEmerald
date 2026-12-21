<script setup lang="ts">
import type { Room } from 'livekit-client'
const props = defineProps<{ roomId:string }>()
const { t } = useI18n()
const { request } = useApi()
const audioRoot = ref<HTMLElement | null>(null)
const active = ref(false)
const joining = ref(false)
const muted = ref(false)
const participants = ref(0)
const error = ref('')
const playbackBlocked = ref(false)
let call: Room | null = null
let disposed = false
async function leave() {
  const previous = call; call = null
  await previous?.disconnect()
  active.value = false; participants.value = 0
  audioRoot.value?.replaceChildren()
}
async function join() {
  if (joining.value || active.value) return
  joining.value = true; error.value = ''
  try {
    const [{Room, RoomEvent, Track}, grant] = await Promise.all([
      import('livekit-client'), request<{url:string,token:string}>('/api/v1/negotiations/'+props.roomId+'/voice',{method:'POST'}),
    ])
    if (disposed) return
    call = new Room({adaptiveStream:true, dynacast:true})
    const current = call
    const count = () => { participants.value = current.remoteParticipants.size }
    current.on(RoomEvent.TrackSubscribed, track => { if (track.kind === Track.Kind.Audio) audioRoot.value?.append(track.attach()) })
    current.on(RoomEvent.TrackUnsubscribed, track => track.detach().forEach(element => element.remove()))
    current.on(RoomEvent.ParticipantConnected, count).on(RoomEvent.ParticipantDisconnected, count)
    current.on(RoomEvent.Disconnected, () => { active.value = false; count() })
    current.on(RoomEvent.AudioPlaybackStatusChanged, () => { playbackBlocked.value = !current.canPlaybackAudio })
    await current.connect(grant.url, grant.token)
    if (disposed) { await leave(); return }
    await current.localParticipant.setMicrophoneEnabled(true)
    await current.startAudio()
    muted.value = false; active.value = true; count()
  } catch { error.value = t('neg.voiceError'); await leave() }
  finally { joining.value = false }
}
async function toggleMute() {
  try { await call?.localParticipant.setMicrophoneEnabled(muted.value); muted.value = !muted.value }
  catch { error.value = t('neg.voiceError') }
}
onBeforeUnmount(() => { disposed = true; void leave() })
</script>
<template>
  <section class="card p-5 space-y-3" aria-labelledby="voice-title">
    <h2 id="voice-title" class="font-display text-xl">{{ t('neg.call') }}</h2>
    <p class="text-sm text-[var(--muted)]">{{ t('neg.recordingOff') }}</p>
    <p v-if="active" role="status">{{ participants ? t('neg.inCall') : t('neg.waiting') }}</p>
    <div class="flex flex-wrap gap-2"><button v-if="!active" type="button" class="btn btn-primary" :disabled="joining" @click="join">{{ joining ? t('loading') : t('neg.joinVoice') }}</button><template v-else><button class="btn btn-ghost" :aria-pressed="muted" @click="toggleMute">{{ t(muted ? 'neg.unmute' : 'neg.mute') }}</button><button class="btn btn-ghost" @click="leave">{{ t('neg.leave') }}</button></template><button v-if="playbackBlocked && active" class="btn btn-ghost" @click="call?.startAudio()">{{ t('neg.playVoice') }}</button></div>
    <p v-if="error" role="alert" class="text-sm">{{ error }}</p><div ref="audioRoot" />
  </section>
</template>
