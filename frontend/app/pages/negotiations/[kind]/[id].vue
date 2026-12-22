<script setup lang="ts">
const { t,locale } = useI18n()
const {request}=useApi()
const packs=ref<any[]>([])
const { room, messages, offers, more, moreOffers, seller, error, busy, connected, presence, refresh, mutate, older, download } = useNegotiation()
const { formatDateTime } = useFormatDate()
const { formatMoney } = useFormatMoney()
const text = ref('')
const language = ref('auto')
const meetingAt = ref('')
const file = ref<File | null>(null)
const picker = ref<HTMLInputElement | null>(null)
const clientId = ref('')
const proposalOpen = ref(false)
const reviewed = ref(false)
const current = computed(() => offers.value.find(o => o.version === room.value?.current_offer))
watch([()=>room.value?.packaging_channel,locale],async([channel])=>{
  if(!channel) return
  try {packs.value=await request<any[]>('/api/v1/packaging',{query:{channel,locale:locale.value}})}
  catch {packs.value=[]}
},{immediate:true})
const fresh = () => ({unit_price:'', shipping:'0', packaging_cost:'0', additional_costs:'0', currency:room.value?.currency,
  notes:'', terms:'', valid_days:14, incoterm:'', transport_mode:'road', named_place:'',weight_g:room.value?.weight_g || 5000,quantity:room.value?.quantity || 1,packaging_code:room.value?.packaging_code || ''})
const form = ref(fresh())
const costKeys = ['unit_price','packaging_cost','shipping','additional_costs'] as const
const diffKeys = [...costKeys,'weight_g','quantity','packaging_code','currency','terms','notes','incoterm','named_place','transport_mode','expiry']
const heading = (key: string) => key === 'weight_g' ? t('product.weight') : key === 'quantity' ? t('product.quantity') : key === 'packaging_code' ? t('product.packaging') : key === 'notes' ? t('admin.notes') : key === 'transport_mode' ? t('neg.transport') : key === 'named_place' ? t('trade.place') : key === 'expiry' ? t('neg.expiry') : key === 'currency' ? t('admin.currency') : key === 'incoterm' ? 'Incoterms® 2020' : t('trade.'+key)
function changes(offer: any) {
  const previous = offers.value.find(o => o.version === offer.version - 1)
  return previous ? diffKeys.filter(key => String(previous.terms[key] ?? '') !== String(offer.terms[key] ?? '')).map(key => ({key, before:previous.terms[key], after:offer.terms[key]})) : []
}
function openProposal(offer?: any) {
  form.value = fresh()
  if (offer) for (const key of Object.keys(form.value)) if (key !== 'valid_days' && offer.terms[key] != null) (form.value as any)[key] = offer.terms[key]
  proposalOpen.value = true
}
async function propose() {
  const {weight_g,quantity,packaging_code,incoterm, transport_mode, named_place, ...rest} = form.value
  const result = await mutate('/offers', {line:{weight_g,quantity,packaging_code},terms:{...rest, currency:room.value.currency,
    ...(room.value.contract_required ? {incoterm,transport_mode,named_place} : {})}})
  if (result) proposalOpen.value = false
}
async function send() {
  if (!text.value.trim() || busy.value) return
  clientId.value ||= createRequestId().replaceAll('-','')
  const payload = {client_id:clientId.value, body:text.value.trim(), language:language.value,
    ...(meetingAt.value ? {meeting_at:new Date(meetingAt.value).toISOString()} : {})}
  let result
  if (file.value) {
    const data = new FormData()
    data.set('revision',String(room.value.revision)); data.set('client_id',payload.client_id)
    data.set('body',payload.body); data.set('file',file.value)
    result = await mutate('/files',{},data)
  } else result = await mutate('/messages',payload)
  if (result) { text.value = ''; meetingAt.value = ''; file.value = null; clientId.value = ''; if(picker.value) picker.value.value = '' }
}
watch([text, file, meetingAt, language], () => { clientId.value = '' })
async function publish() {
  if (!reviewed.value) return
  const result = await mutate('/proforma', {reviewed:true})
  if (result) await navigateTo(useLocalePath()('/invoices/' + result.id))
}
</script>
<template>
  <section class="container-page py-10 lg:py-16">
    <header class="mb-8 space-y-3"><p class="section-kicker">{{ t('brand.name') }} · {{ room?.number }}</p><h1 class="font-display text-3xl sm:text-5xl">{{ t('neg.title') }}</h1><p class="text-[var(--muted)]">{{ t('neg.intro') }}</p></header>
    <p v-if="error" class="card p-4 mb-4" role="alert">{{ error }} <button type="button" class="underline" @click="refresh">{{ t('neg.retry') }}</button></p>
    <p v-if="!room && !error" role="status">{{ t('loading') }}</p>
    <template v-if="room">
      <div class="mb-6 flex flex-wrap items-center justify-between gap-3 text-sm"><span role="status">{{ connected ? '●' : '○' }} {{ t(connected ? 'neg.live' : 'neg.reconnecting') }}</span><NuxtLinkLocale to="/orders" class="underline">{{ t('nav.myOrders') }}</NuxtLinkLocale></div>
      <div class="grid gap-6 xl:grid-cols-2 items-start">
        <NegotiationVoice v-if="room.capabilities.voice" :room-id="room.id" class="xl:col-span-2" />
        <p class="xl:col-span-2 flex flex-wrap gap-4 text-xs"><span v-for="side in ['buyer','seller']" :key="side">{{ presence[side] ? '●' : '○' }} {{ t('neg.'+side) }} · {{ t(presence[side]?'ai.present':'ai.absent') }}</span></p>
        <section class="card overflow-hidden" aria-labelledby="conversation-title">
          <div class="p-5 border-b border-[var(--line)]"><h2 id="conversation-title" class="font-display text-2xl">{{ t('neg.conversation') }}</h2></div>
          <div class="p-4 sm:p-6 space-y-4 max-h-[34rem] overflow-y-auto" role="log" aria-live="polite" aria-relevant="additions">
            <button v-if="more" class="btn btn-ghost w-full" :disabled="busy" @click="older('messages')">{{ t('neg.more') }}</button>
            <article v-for="message in messages" :key="message.id" class="p-4 rounded-2xl border border-[var(--line)] break-words" :class="message.role === (seller ? 'seller' : 'buyer') ? 'bg-[var(--bg-soft)]' : ''">
              <div class="flex flex-wrap gap-2 text-xs text-[var(--muted)] mb-2"><strong>{{ t('neg.'+message.role) }}</strong><time>{{ formatDateTime(message.created_at) }}</time></div>
              <p class="whitespace-pre-wrap" dir="auto">{{ message.body }}</p>
              <p v-if="message.meeting_at" class="mt-3 text-sm">{{ t('neg.meeting') }} · {{ formatDateTime(message.meeting_at) }}</p>
              <button v-if="message.file_name" class="underline mt-3 text-sm" @click="download(message)">{{ t('neg.download') }} · {{ message.file_name }}</button>
            </article>
          </div>
          <form class="p-5 border-t border-[var(--line)] space-y-3" @submit.prevent="send">
            <label class="block text-sm">{{ t('neg.message') }}<textarea v-model="text" class="field mt-2" rows="3" required maxlength="6000" dir="auto" :disabled="busy" data-testid="neg-message" /></label>
            <div class="flex flex-wrap gap-3 items-end">
              <label class="grow text-xs">{{ t('neg.original') }}<select v-model="language" class="field mt-1"><option value="auto">{{ t('neg.auto') }}</option><option v-for="loc in ['fa','en','ar','tr']" :key="loc" :value="loc">{{ loc.toUpperCase() }}</option></select></label>
              <button class="btn btn-primary" :disabled="busy || !text.trim()">{{ t('neg.send') }}</button>
            </div>
            <details class="text-sm"><summary class="cursor-pointer">{{ t('neg.attach') }} · {{ t('neg.meeting') }}</summary><div class="mt-3 grid gap-3"><label>{{ t('neg.attach') }}<input ref="picker" class="field mt-1" type="file" accept=".pdf,.png,.jpg,.jpeg,.webp" @change="file = ($event.target as HTMLInputElement).files?.[0] || null" /></label><label v-if="!file">{{ t('neg.meetingAt') }}<input v-model="meetingAt" type="datetime-local" class="field mt-1" /></label></div></details>
          </form>
        </section>
        <section class="space-y-4" aria-labelledby="proposals-title">
          <header class="flex flex-wrap items-center justify-between gap-3"><h2 id="proposals-title" class="font-display text-2xl">{{ t('neg.proposals') }}</h2><button v-if="!room.finalized_at" class="btn btn-primary" @click="openProposal()">{{ t('neg.proposal') }}</button></header>
          <p v-if="!offers.length" class="card p-6 text-[var(--muted)]">{{ t('neg.noProposals') }}</p>
          <p v-if="room.finalized_at" class="card p-5">{{ t('neg.finalized') }}</p>
          <article v-for="offer in offers" :key="offer.version" class="card p-5 sm:p-6 space-y-4">
            <header class="flex justify-between gap-3"><strong>{{ t('neg.version') }} {{ offer.version }} · {{ t('neg.'+offer.role) }}</strong><span class="text-sm">{{ offer.status === 'agreed' ? '✓ ' : '' }}{{ t('neg.'+offer.status) }}</span></header>
            <p class="font-display text-3xl" dir="auto">{{ formatMoney(offer.terms.total, room.currency) }}</p>
            <p class="text-sm text-[var(--muted)]">{{ offer.terms.quantity }} × {{ offer.terms.weight_g / 1000 }} {{ t('product.kg') }} · {{ offer.terms.packaging_code }} · {{ t('neg.expiry') }} {{ formatDateTime(offer.expires_at) }}</p>
            <dl class="grid grid-cols-2 gap-3 text-sm"><div v-for="key in costKeys" :key="key"><dt class="text-[var(--muted)]">{{ heading(key) }}</dt><dd>{{ formatMoney(offer.terms[key], room.currency) }}</dd></div></dl>
            <p v-if="offer.terms.incoterm" class="text-sm">Incoterms® 2020 · {{ offer.terms.incoterm }} · {{ offer.terms.named_place }} · {{ t('neg.'+offer.terms.transport_mode) }}</p>
            <p v-if="offer.terms.terms" class="whitespace-pre-wrap text-sm" dir="auto">{{ offer.terms.terms }}</p><p v-if="offer.terms.notes" class="whitespace-pre-wrap text-sm" dir="auto">{{ offer.terms.notes }}</p>
            <details v-if="offer.version > 1" class="text-sm"><summary class="cursor-pointer">{{ t('neg.compare') }}</summary><dl class="mt-3 space-y-2"><div v-for="change in changes(offer)" :key="change.key"><dt>{{ heading(change.key) }}</dt><dd class="break-words" dir="auto"><del>{{ change.before || '—' }}</del> → {{ change.after || '—' }}</dd></div><p v-if="!changes(offer).length">{{ t('neg.unchanged') }}</p></dl></details>
            <div class="text-xs space-y-1"><p>{{ offer.buyer_approved_at ? '✓' : '○' }} {{ t('neg.buyerApproval') }} · {{ offer.buyer_approved_at ? formatDateTime(offer.buyer_approved_at) : t('neg.noApproval') }}</p><p>{{ offer.seller_approved_at ? '✓' : '○' }} {{ t('neg.sellerApproval') }} · {{ offer.seller_approved_at ? formatDateTime(offer.seller_approved_at) : t('neg.noApproval') }}</p></div>
            <div v-if="offer.version === room.current_offer && !room.finalized_at" class="flex flex-wrap gap-2">
              <template v-if="offer.status === 'proposed'"><button class="btn btn-primary" :disabled="busy || !!(seller ? offer.seller_approved_at : offer.buyer_approved_at)" @click="mutate('/decisions',{version:offer.version,action:'approve'})">{{ t('neg.approve') }}</button><button class="btn btn-ghost" :disabled="busy" @click="mutate('/decisions',{version:offer.version,action:'reject'})">{{ t('neg.reject') }}</button></template>
              <button class="btn btn-ghost" :disabled="busy" @click="openProposal(offer)">{{ t('neg.counter') }}</button>
            </div>
          </article>
          <button v-if="moreOffers" class="btn btn-ghost w-full" :disabled="busy" @click="older('offers')">{{ t('neg.moreOffers') }}</button>
          <form v-if="seller && current?.status === 'agreed' && !room.finalized_at" class="card p-5 space-y-4" @submit.prevent="publish"><p class="text-sm">{{ t('neg.lock') }}</p><label class="flex items-start gap-2"><input v-model="reviewed" type="checkbox" required class="mt-1" />{{ t('trade.checked') }}</label><button class="btn btn-primary" :disabled="busy || !reviewed">{{ t('neg.publish') }}</button></form>
        </section>
      </div>
      <NegotiationAssistant v-if="room.capabilities.ai" :room="room" :messages="messages" :seller="seller" class="mt-6" @changed="refresh" />
      <NegotiationData :room-id="room.id" :revision="room.revision" class="mt-6" @changed="refresh" />
      <footer class="mt-8 grid gap-3 text-sm text-[var(--muted)]"><p>{{ t('neg.privacy') }}</p><p v-if="!room.capabilities.voice">{{ t('neg.unavailable') }}</p></footer>
      <AdminDialog :open="proposalOpen" :title="t('neg.proposal')" @close="proposalOpen = false"><form class="grid gap-4 sm:grid-cols-2" @submit.prevent="propose"><label>{{ t('product.packaging') }}<select v-model="form.packaging_code" required class="field" name="packaging_code"><option v-for="pack in packs" :key="pack.code" :value="pack.code">{{ pack.title }}</option></select></label><label>{{ t('product.weight') }} · {{ t('product.g') }}<input v-model.number="form.weight_g" name="weight_g" class="field" required type="number" min="1" step="1" /></label><label>{{ t('product.quantity') }}<input v-model.number="form.quantity" name="quantity" class="field" required type="number" min="1" step="1" /></label><p class="text-sm">{{ room.currency }}</p><label v-for="key in costKeys" :key="key">{{ heading(key) }}<input v-model="form[key]" :name="key" required type="number" :min="key==='unit_price' ? (room.currency==='IRR' ? 1 : 0.01) : 0" :step="room.currency==='IRR' ? 1 : 0.01" class="field" /></label><label>{{ t('trade.validity') }}<input v-model.number="form.valid_days" class="field" required type="number" min="1" max="365" /></label><template v-if="room.contract_required"><IncotermFields v-model:rule="form.incoterm" v-model:mode="form.transport_mode" /><label>{{ t('trade.place') }}<input v-model="form.named_place" required minlength="2" maxlength="250" class="field" /></label></template><label class="sm:col-span-2">{{ t('trade.terms') }}<textarea v-model="form.terms" :required="room.contract_required" maxlength="12000" class="field" /></label><label class="sm:col-span-2">{{ t('admin.notes') }}<textarea v-model="form.notes" :required="Number(form.additional_costs)>0" maxlength="2000" class="field" /></label><p v-if="error" role="alert" class="sm:col-span-2">{{ error }}</p><button class="btn btn-primary sm:col-span-2" :disabled="busy">{{ t('actions.submit') }}</button></form></AdminDialog>
    </template>
  </section>
</template>
