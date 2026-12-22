<script setup lang="ts">
import {deliveryRules} from '~/utils/deliveryRules'
const rule = defineModel<string>("rule", { required: true })
const mode = defineModel<string>("mode", { required: true })
const { t } = useI18n()
const waterOnly = ["FAS", "FOB", "CFR", "CIF"]
const modes = ["road", "air", "rail", "sea", "inland_waterway", "multimodal"]
const rules = Object.keys(deliveryRules)
watch(mode, value => { if (!['sea','inland_waterway'].includes(value) && waterOnly.includes(rule.value)) rule.value = '' })
</script>
<template>
  <label>{{ t('neg.transport') }}<select v-model="mode" required class="field" name="transport_mode"><option value="" disabled>{{ t('neg.suggest') }}</option><option v-for="item in modes" :key="item" :value="item">{{ t('neg.'+item) }}</option></select></label>
  <label>Incoterms® 2020<select v-model="rule" required class="field" name="incoterm"><option value="" disabled>{{ t('neg.suggest') }}</option><option v-for="item in rules" :key="item" :value="item" :disabled="waterOnly.includes(item) && !['sea','inland_waterway'].includes(mode)">{{ item }}</option></select></label>
  <p class="text-sm text-[var(--muted)] sm:col-span-2">{{ t('neg.ruleHint') }}</p>
  <IncotermGuide :rule="rule" />
</template>
