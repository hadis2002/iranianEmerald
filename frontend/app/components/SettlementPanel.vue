<script setup lang="ts">
import BankCardPanel from "~/components/checkout/BankCardPanel.vue"
const props = defineProps<{ order: any, admin?: boolean }>()
const emit = defineEmits<{ update: [order: any] }>()
const { request, upload, token } = useApi()
const { t } = useI18n()
const pdf=usePdfDownload()
const api = useRuntimeConfig().public.apiBase
const { formatDateTime } = useFormatDate()
const { show } = useToast()
const trade = computed(() => props.order.trade || {})
const crypto = computed(() => trade.value.crypto)
const now = ref(Date.now())
let clock: ReturnType<typeof setInterval>
onMounted(() => { clock = setInterval(() => { now.value = Date.now() }, 5000) })
onUnmounted(() => clearInterval(clock))
const expired = computed(() => crypto.value && Date.parse(crypto.value.expires) <= now.value)
const packing = reactive({ shipment:"", packages:"", cartons:"", gross_g:"", dimensions_cm:"", materials:"", marks:"" })
watch(() => trade.value.packing, value => {
  if (value) for (const key of Object.keys(packing) as (keyof typeof packing)[]) packing[key] = value[key]
}, { immediate:true })
const pending = computed(() => props.order.payments.find((p: any) => p.status === "receipt_submitted"))
const alerts = useAlert()
const blocked = computed(() => ["requested","refund_due"].includes(trade.value.cancellation?.state))
const canPay = computed(() => !pending.value && !blocked.value &&
  (!trade.value.proforma_until || Date.parse(trade.value.proforma_until)>now.value) && ["pending_confirmation","payment_failed"].includes(props.order.status))
const canSign = computed(() => !blocked.value && props.order.status === "awaiting_contract" &&
  trade.value.contract_status === (props.admin ? "awaiting_seller" : "awaiting_buyer"))
const busy = ref(false)
const error = ref("")
const path = computed(() => "/api/v1/orders/" + props.order.id + "/")
const txid = ref("")
const receipt = ref("")
const review = reactive({ received:"", confirmations:0, verified:false, note:"" })
const rate = reactive({ usd_per_coin:"", minutes:"", precision:"", source:"", legal_review:false })
const refund = reactive({ amount:"", reference:"", reason:"", destination_hint:"", memo:"", network:undefined as string | undefined, verified:false })
async function send(action: string, body: unknown) {
  if (busy.value) return
  if (["refunds","case"].includes(action) && !await alerts.confirm(t("admin.confirmStatus"))) return
  busy.value = true
  error.value = ""
  try {
    const url = path.value + action + (action==="contract" ? "?version="+trade.value.contract.version : "")
    const updated = body instanceof FormData ? await upload(url, body)
      : await request(props.admin && !["case","agreement"].includes(action) ? url.replace("/v1/", "/v1/admin/") : url, { method:"POST", body })
    emit("update", updated)
    if (action==="refunds") Object.assign(refund,{amount:"",reference:"",reason:"",destination_hint:"",memo:"",network:undefined,verified:false})
    show(t("admin.updated"), "ok")
  } catch { error.value = t("trade.failed") }
  finally { busy.value = false }
}
async function download(kind: string, filename?:string) {
  try {
    const file = await $fetch<Blob>(api + path.value + (filename ? kind : "files/" + kind), {
      responseType:"blob", credentials:"include", headers:token.value ? { Authorization:"Bearer " + token.value } : {},
    })
    const link = document.createElement("a")
    link.href = URL.createObjectURL(file)
    link.download = props.order.order_number + "-" + (filename || kind + (kind === "receipt" ? "" : ".pdf"))
    link.click()
    setTimeout(() => URL.revokeObjectURL(link.href), 5000)
  } catch { error.value = t("errors.notFound") }
}
function sendFile(action: string, event: Event) {
  send(action, new FormData(event.currentTarget as HTMLFormElement))
}
</script>
<template>
  <section class="card grid gap-4 p-5 text-sm break-words min-w-0" :aria-busy="busy">
    <strong>{{ order.order_number }} · {{ order.total }} {{ order.currency }}</strong>
    <NuxtLinkLocale v-if="trade.proforma_id" :to="'/invoices/'+trade.proforma_id" class="underline">{{ trade.proforma }}</NuxtLinkLocale>
    <NuxtLinkLocale v-if="trade.invoice_id" :to="'/invoices/'+trade.invoice_id" class="underline">{{ trade.invoice }}</NuxtLinkLocale>
    <details v-if="trade.contract || trade.packing || trade.invoice_id" class="border-y border-[var(--line)] py-3"><summary class="cursor-pointer font-semibold">{{ t('pdf.archive') }}</summary><div class="mt-3 flex flex-wrap gap-2"><button v-if="trade.contract && trade.contract.state!=='draft'" class="btn btn-ghost" :disabled="pdf.busy.value" @click="pdf.download(path+'pdf/contract',order.order_number+'-contract')">{{ t('pdf.contract') }} · PDF</button><button v-if="trade.packing" class="btn btn-ghost" :disabled="pdf.busy.value" @click="pdf.download(path+'pdf/packing',order.order_number+'-packing')">{{ t('pdf.packing') }} · PDF</button><button v-if="trade.invoice_id" class="btn btn-ghost" :disabled="pdf.busy.value" @click="pdf.download(path+'pdf/payment_receipt',order.order_number+'-payment')">{{ t('pdf.payment') }} · PDF</button><button v-for="refund in trade.refunds || []" :key="refund.number" class="btn btn-ghost" :disabled="pdf.busy.value" @click="pdf.download(path+'pdf/refund_receipt?reference='+encodeURIComponent(refund.number),refund.number)">{{ t('pdf.refund') }} · {{ refund.number }} · PDF</button></div><p v-if="pdf.error.value" class="mt-2" role="alert">{{ pdf.error.value }}</p></details>
    <p v-if="trade.incoterm">Incoterms® 2020 · {{ trade.incoterm }} · {{ trade.named_place }}</p>
    <IncotermGuide v-if="trade.incoterm" :rule="trade.incoterm" />
    <p v-if="trade.terms && !trade.contract_required" class="whitespace-pre-wrap">{{ trade.terms }}</p>
    <div v-if="trade.contract_required" class="space-y-2">
      <AgreementPanel :order="order" :admin="admin" :busy="busy" @send="send" />
      <button v-if="trade.signatures?.buyer" class="btn btn-ghost" @click="download('buyer')">{{ t("trade.buyer") }}</button>
      <button v-if="trade.signatures?.seller" class="btn btn-ghost" @click="download('seller')">{{ t("trade.seller") }}</button>
      <form v-if="canSign" @submit.prevent="sendFile('contract',$event)">
        <label>{{ t(admin ? 'trade.seller' : 'trade.buyer') }}<input class="field" name="file" type="file" accept=".pdf" required /></label>
        <button class="btn btn-primary" :disabled="busy">{{ t("actions.submit") }}</button>
      </form>
    </div>
    <template v-if="order.currency === 'USD'">
      <div v-if="crypto && (!expired || !canPay)" class="space-y-2">
        <p dir="ltr">{{ crypto.amount }} {{ crypto.asset }} · {{ crypto.network }}</p>
        <code class="break-all" dir="ltr">{{ crypto.address }}</code>
        <p v-if="crypto.instructions" class="whitespace-pre-line">{{ crypto.instructions }}</p>
        <div v-if="canPay && !expired" class="flex flex-wrap gap-2">
          <CopyValue :value="crypto.address" :label="t('receiving.wallet')" />
          <CopyValue :value="crypto.amount" :label="t('receiving.copy')" />
        </div>
        <WalletQr v-if="!admin && canPay && !expired" :address="crypto.address" />
        <p>{{ crypto.source }} · {{ crypto.rate }} USD / {{ crypto.asset }}</p>
        <p>{{ t('trade.until') }} {{ formatDateTime(crypto.expires) }}</p>
        <p>{{ t("trade.fee") }}</p>
      </div>
      <form v-if="admin && canPay && (!crypto || expired)" class="grid gap-3" @submit.prevent="send('rate',rate)">
        <label v-for="key in (['usd_per_coin','source','precision','minutes'] as const)" :key="key">{{ t('trade.'+key) }}<input class="field" v-model="rate[key]" :name="key" required /></label>
        <label><input type="checkbox" name="legal_review" v-model="rate.legal_review" required /> {{ t('trade.legal') }}</label>
        <button class="btn btn-primary" :disabled="busy">{{ t("actions.submit") }}</button>
      </form>
      <form v-else-if="!admin && canPay && crypto && !expired" @submit.prevent="send('crypto',{ txid })">
        <label>TxID<input class="field" required name="txid" v-model="txid" pattern="(0x)?[a-fA-F0-9]{64}" dir="ltr" /></label>
        <button class="btn btn-primary" :disabled="busy">{{ t("actions.submit") }}</button>
      </form>
      <p v-else-if="!admin && canPay">{{ t("trade.wait") }}</p>
    </template>
    <form v-else-if="!admin && canPay && order.bank?.card_number" class="grid gap-3" @submit.prevent="sendFile('receipt',$event)">
      <BankCardPanel :holder="order.bank.holder" :card-number="order.bank.card_number" :sheba="order.bank.sheba" />
      <CopyValue :value="String(Number(order.total))" :label="t('receiving.copy')" />
      <label>{{ t("receiving.date") }}<input class="field" type="date" name="paid_on" required /></label>
      <label>{{ t("trade.amount") }} · IRR<input class="field" name="declared_amount" type="number" min="1" :value="Number(order.total)" required /></label>
      <label>{{ t("trade.reference") }}<input v-model="receipt" name="reference" class="field" required /></label>
      <input type="file" class="field" name="file" accept=".jpg,.jpeg,.png,.webp,.pdf" required />
      <button class="btn btn-primary" :disabled="busy">{{ t("actions.submit") }}</button>
    </form>
    <div v-if="pending" class="grid gap-3">
      <p>{{ t("status.receipt_submitted") }} · <bdi class="break-all">{{ pending.ref_number }}</bdi></p>
      <p v-if="pending.paid_on">{{ t("receiving.date") }} · {{ pending.paid_on }}</p>
      <button v-if="pending.has_receipt" class="btn btn-ghost" @click="download('receipt')">{{ t("checkout.receipt") }}</button>
      <form v-if="admin" @submit.prevent="send('receipt/review',{...review,action:'approve'})" class="grid gap-2">
        <label>{{ t('trade.received') }} · {{ crypto?.asset || order.currency }}<input class="field" required name="received" v-model="review.received" /></label>
        <label v-if="crypto">{{ t("trade.confirmations") }} ≥ {{ crypto.confirmations }}<input class="field" name="confirmations" type="number" v-model="review.confirmations" :min="crypto.confirmations" required /></label>
        <label><input type="checkbox" name="verified" v-model="review.verified" required /> {{ t("trade.verified") }}</label>
        <button class="btn btn-primary" :disabled="busy">{{ t("admin.approveReceipt") }}</button>
        <input class="field" v-model="review.note" :placeholder="t('admin.notes')" />
        <button type="button" class="btn btn-ghost" :disabled="busy || !review.note.trim()" @click="send('receipt/review',{note:review.note,action:'reject'})">{{ t("admin.rejectReceipt") }}</button>
      </form>
    </div>
    <details v-if="admin && order.status === 'ready_to_ship'">
      <summary>{{ t("packing.title") }}</summary>
      <form class="grid gap-3 mt-3" @submit.prevent="send('packing',packing)">
        <label v-for="(_, key) in packing" :key="key">
          {{ t('packing.' + key) }}
          <input v-model="packing[key]" :name="key" class="field" required
            :type="['packages','cartons','gross_g'].includes(key) ? 'number' : 'text'" :min="key === 'cartons' ? 0 : 1" />
        </label>
        <button class="btn btn-primary" :disabled="busy">{{ t("actions.submit") }}</button>
      </form>
    </details>
    <NuxtLinkLocale v-if="trade.packing" class="btn btn-ghost" :to="'/packing/' + order.id">{{ t('packing.title') }}</NuxtLinkLocale>
    <p v-if="trade.shipment">{{ t('trade.batch') }} {{ trade.shipment.batch }} · {{ trade.shipment.produced_on }} – {{ trade.shipment.expires_on }}</p>
    <p v-for="r in trade.refunds" :key="r.reference">{{ t('trade.refund') }} · {{ r.amount }} {{ order.currency }} · {{ r.reference }}</p>
    <details v-if="admin && trade.invoice && order.status !== 'refunded'">
      <summary>{{ t("trade.refund") }}</summary>
      <form @submit.prevent="send('refunds',refund)" class="grid gap-2 mt-3">
        <label v-for="key in (['amount','reference','reason'] as const)" :key="key">{{ t('trade.'+key) }}<input class="field" v-model="refund[key]" required /></label>
        <label>{{ t('workflow.destination_hint') }}<input class="field" v-model="refund.destination_hint" minlength="4" maxlength="4" required /></label>
        <label v-if="crypto">{{ t("workflow.network") }}<input class="field" v-model="refund.network" required /></label>
        <label>{{ t('workflow.memo') }}<textarea class="field" v-model="refund.memo" /></label>
        <label><input type="checkbox" v-model="refund.verified" required /> {{ t("workflow.refundCheck") }}</label>
        <button class="btn btn-ghost" :disabled="busy">{{ t("actions.submit") }}</button>
      </form>
    </details>
    <OrderActions :order="order" :admin="admin" :busy="busy" @send="send" @download="download" />
    <p v-if="error" role="alert">{{ error }}</p>
  </section>
</template>
