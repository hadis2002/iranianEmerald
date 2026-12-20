<script setup lang="ts">
const props = defineProps<{order:any, admin?:boolean, busy:boolean}>()
const emit = defineEmits<{ send:[action:string, body:any] }>()
const { t } = useI18n()
const note = ref("")
const terms = ref("")
const reviewed = ref(false)
const agreement = computed(() => props.order.trade.contract)
watch(agreement, value => {
  terms.value = value?.terms || ""
  reviewed.value = false
  note.value = ""
}, {immediate:true})
function act(action:string) {
  emit("send","agreement",{action,version:agreement.value.version,
    terms:props.admin ? terms.value : undefined,note:note.value.trim() || undefined,reviewed:reviewed.value})
}
</script>
<template>
  <div v-if="agreement" class="grid gap-3">
    <NuxtLinkLocale class="underline" target="_blank" :to="'/agreement/'+order.id">{{ t('workflow.contract') }} · {{ agreement.number }} · {{ t("commerce.version") }} {{ agreement.version }}</NuxtLinkLocale>
    <p>{{ t('workflow.'+agreement.state) }}</p>
    <p v-if="agreement.note">{{ agreement.note }}</p>
    <NuxtLinkLocale v-for="old in order.trade.contract_history" :key="old.version" class="underline" :to="'/agreement/'+order.id+'?version='+old.version">{{ t("workflow.superseded") }} · {{ old.version }}</NuxtLinkLocale>
    <template v-if="order.status === 'awaiting_contract' && !['requested','refund_due'].includes(order.trade.cancellation?.state)">
      <template v-if="admin && ['draft','revision_requested'].includes(agreement.state)">
        <label>{{ t('workflow.clauses') }}<textarea class="field" rows="6" name="agreement-terms" v-model="terms" /></label>
        <label><input name="agreement-reviewed" type="checkbox" v-model="reviewed" /> {{ t('commerce.reviewed') }}</label>
        <button class="btn btn-ghost" :disabled="busy || terms.trim().length < 3" @click="act('draft')">{{ t('workflow.draft') }}</button>
        <button class="btn btn-primary" data-testid="agreement-issue" :disabled="busy || !reviewed || terms.trim().length < 3" @click="act('issue')">{{ t('workflow.issue') }}</button>
      </template>
      <template v-if="!admin && ['issued','under_review'].includes(agreement.state)">
        <p class="whitespace-pre-wrap">{{ agreement.terms }}</p>
        <button v-if="agreement.state==='issued'" :disabled="busy" class="btn btn-ghost" @click="act('review')">{{ t("workflow.review") }}</button>
        <label><input type="checkbox" name="agreement-accepted" v-model="reviewed" /> {{ t("workflow.accept") }}</label>
        <button class="btn btn-primary" data-testid="agreement-accept" :disabled="busy || !reviewed" @click="act('accept')">{{ t("actions.accept") }}</button>
        <label>{{ t("trade.reason") }}<textarea v-model="note" class="field" /></label>
        <button v-for="action in ['revise','reject']" :key="action" :disabled="busy || note.trim().length < 3" class="btn btn-ghost" @click="act(action)">{{ t("workflow."+action) }}</button>
      </template>
    </template>
  </div>
  <p v-else>{{ t("workflow.draft") }}</p>
</template>
