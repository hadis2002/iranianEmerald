<script setup lang="ts">
import {deliveryRules,type DeliveryRule} from '~/utils/deliveryRules'
const props=defineProps<{rule:string}>()
const {t}=useI18n()
const info=computed(()=>Object.hasOwn(deliveryRules,props.rule) ? deliveryRules[props.rule as DeliveryRule] : null)
</script>
<template>
  <details v-if="info" class="rounded-xl border border-[var(--line)] p-4 text-sm sm:col-span-2" data-testid="incoterm-guide">
    <summary class="cursor-pointer font-semibold">{{rule}} · {{t('delivery.summary')}}</summary>
    <dl class="mt-4 grid gap-3">
      <div><dt class="font-semibold">{{t('delivery.risk')}}</dt><dd class="mt-1 text-[var(--muted)]">{{t('delivery.risks.'+info.risk)}}</dd></div>
      <div><dt class="font-semibold">{{t('delivery.cost')}}</dt><dd class="mt-1 text-[var(--muted)]">{{t('delivery.costs.'+info.cost)}}</dd></div>
      <div><dt class="font-semibold">{{t('delivery.export')}}</dt><dd>{{t('delivery.'+info.export)}}</dd></div>
      <div><dt class="font-semibold">{{t('delivery.import')}}</dt><dd>{{t('delivery.'+info.import)}}</dd></div>
      <div><dt class="font-semibold">{{t('delivery.insurance')}}</dt><dd class="mt-1 text-[var(--muted)]">{{t('delivery.cover.'+info.insurance)}}</dd></div>
    </dl>
    <p class="mt-4 text-xs text-[var(--muted)]">{{t('delivery.notice')}}</p>
    <a class="mt-3 inline-block underline" href="https://iccwbo.org/business-solutions/incoterms-rules/" target="_blank" rel="noopener noreferrer">{{t('delivery.source')}}</a>
  </details>
</template>
