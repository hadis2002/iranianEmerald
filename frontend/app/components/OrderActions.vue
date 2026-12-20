<script setup lang="ts">
const props = defineProps<{order:any, admin?:boolean, busy:boolean}>()
const emit = defineEmits<{ send:[action:string,body:any], download:[path:string, filename:string] }>()
const { request } = useApi()
const { t } = useI18n()
const { formatDateTime } = useFormatDate()
const trade = computed(() => props.order.trade)
const kind = ref("complaint")
const file = ref<HTMLInputElement>()
const reason = ref("")
const history = ref<any>()
const error = ref(false)
const required = ref<string[]>([])
const exportKinds = ["origin","health","analysis","transport","insurance","customs","supporting"]
const files = computed(() => ["complaint",...(props.admin ? ["refund",...(trade.value.contract_required ? exportKinds : [])] : [])])
const cancellable = computed(() => !props.admin &&
  ["pending_confirmation","payment_failed","confirmed","preparing","ready_to_ship","awaiting_contract"].includes(props.order.status)
  && !props.order.payments.some((p:any) => p.status === "receipt_submitted")
  && !["requested","refund_due"].includes(trade.value.cancellation?.state))
watch(() => props.order, async (order, _, cleanup) => {
  reason.value = ""
  required.value = [...(order.trade.required_documents || [])]
  let valid = true
  cleanup(() => { valid=false })
  try {
    const data = await request("/api/v1/orders/" + order.id + "/history")
    if (valid) { history.value = data; error.value = false }
  } catch { if (valid) error.value = true }
}, {immediate:true})
function submitFile() {
  if (!file.value?.files?.length) return
  const body = new FormData()
  body.append("file",file.value.files[0])
  emit("send","documents/"+kind.value,body)
}
</script>
<template>
  <section class="space-y-4">
    <p v-if="trade.consent">{{ t('commerce.agreed') }} · <NuxtLinkLocale class="underline" :to="'/terms?version='+trade.consent.version">{{ t('commerce.version') }} {{ trade.consent.version }}</NuxtLinkLocale> · {{ formatDateTime(trade.consent.accepted_at) }}</p>
    <details>
      <summary>{{ t("workflow.documents") }} · {{ trade.documents?.length || 0 }}</summary>
      <form class="grid gap-2 my-3" @submit.prevent="submitFile">
        <select class="field" v-model="kind" :aria-label="t('workflow.documents')"><option v-for="k in files" :key="k" :value="k">{{ t("workflow."+k) }}</option></select>
        <input ref="file" class="field" type="file" required accept=".pdf,.jpg,.jpeg,.png,.webp" :aria-label="t('workflow.documents')"/>
        <button class="btn btn-ghost" :disabled="busy">{{ t("actions.submit") }}</button>
      </form>
      <button v-for="doc in trade.documents" :key="doc.id" class="btn btn-ghost" @click="emit('download','documents/'+doc.id,doc.kind+'-'+doc.version+'.'+doc.media)">
        {{ t("workflow."+doc.kind) }} · {{ doc.version }} · {{ formatDateTime(doc.at) }}
      </button>
      <div v-if="admin && trade.contract_required && !['cancelled','refunded','delivered','shipped'].includes(order.status)" class="grid gap-2">
        <strong>{{ t("workflow.requirements") }}</strong>
        <label v-for="k in exportKinds" :key="k"><input type="checkbox" v-model="required" :value="k" /> {{ t('workflow.'+k) }}</label>
        <button class="btn btn-ghost" :disabled="busy" @click="emit('send','requirements',{kinds:required})">{{ t("actions.save") }}</button>
      </div>
    </details>
    <p v-if="trade.cancellation">{{ t("workflow."+trade.cancellation.state) }} · {{ trade.cancellation.reason }} {{ trade.cancellation.decision }}</p>
    <details>
      <summary>{{ t("workflow.cases") }}</summary>
      <NuxtLinkLocale v-if="!admin" class="btn btn-ghost" :to="'/tickets?order='+order.id">{{ t("nav.support") }}</NuxtLinkLocale>
      <p v-for="ticket in history?.tickets" :key="ticket.id"><NuxtLinkLocale class="underline" :to="admin ? '/admin/tickets' : '/tickets/'+ticket.id">{{ ticket.ticket_number }}</NuxtLinkLocale></p>
      <div v-if="cancellable || admin" class="grid gap-2 mt-4">
        <p v-for="note in trade.internal_notes" :key="note.at">{{ formatDateTime(note.at) }} · {{ note.message }}</p>
        <label>{{ t(admin ? 'workflow.note':'trade.reason') }}<textarea class="field" v-model="reason" maxlength="1500" /></label>
        <button v-for="action in admin ? (trade.cancellation?.state==='requested' ? ['note','approve','deny'] : ['note']) : ['request']"
          :key="action" class="btn btn-ghost" :disabled="busy || reason.trim().length<3" @click="emit('send','case',{action,reason})">{{ t('workflow.'+action) }}</button>
      </div>
    </details>
    <details>
      <summary>{{ t('commerce.history') }}</summary>
      <p v-if="error" role="alert">{{ t('errors.offline') }}</p>
      <ol class="border-s ps-4 space-y-3 my-4">
        <li>{{ formatDateTime(order.created_at) }} · {{ t("orders.number") }} {{ order.order_number }}</li>
        <li v-for="p in order.payments" :key="p.id">{{ t('status.'+p.status) }} · {{ p.amount }} {{ order.currency }}</li>
        <li v-for="(row,i) in history?.events" :key="i">{{ formatDateTime(row.at) }} ·
          {{ row.action === 'order.status' ? t("status."+row.status) : row.action.startsWith('contract.') ? t('workflow.contract') : row.action.startsWith('document.') ? t('workflow.documents') : row.action.startsWith('shipment.') ? t('commerce.shipping') : row.action==='payment.refunded' ? t('trade.refund') : row.action.startsWith('payment.') ? t('checkout.paymentInfo') : row.action==='order.note' ? t('workflow.note') : t('commerce.refunds') }}
        </li>
      </ol>
    </details>
  </section>
</template>
