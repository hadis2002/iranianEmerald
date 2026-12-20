<script setup lang="ts">
const { t } = useI18n()
const props = defineProps<{ tariff: {
  channel: string, currency: string, countries: string[], min_days: number, max_days: number,
  base_cost: string, per_kg_cost: string,
} }>()
const destinations = computed({
  get: () => props.tariff.countries.join(", "),
  set: (value: string) => { props.tariff.countries = value.split(/[,،]/).map(code => code.trim().toUpperCase()).filter(Boolean) },
})
</script>
<template>
  <div class="grid gap-3 sm:grid-cols-2 md:col-span-full xl:grid-cols-3">
    <AppSelect v-model="tariff.channel" :options="[
      { value: 'retail', label: t('nav.product') },
      { value: 'wholesale', label: t('nav.wholesale') },
      { value: 'export', label: t('nav.export') },
    ]" />
    <label>{{ t("catalogEditor.currency") }}
      <select class="field" v-model="tariff.currency"><option>IRR</option><option>USD</option></select>
    </label>
    <label>{{ t("catalogEditor.countries") }}<input class="field" dir="ltr" required v-model.lazy="destinations" /></label>
    <label>{{ t("admin.baseCost") }}<input class="field" type="number" min="0" :step="tariff.currency === 'IRR' ? 1 : 0.01" required v-model="tariff.base_cost" /></label>
    <label>{{ t("admin.perKg") }}<input class="field" type="number" min="0" :step="tariff.currency === 'IRR' ? 1 : 0.01" required v-model="tariff.per_kg_cost" /></label>
    <label>{{ t("catalogEditor.minDays") }}<input class="field" type="number" min="0" max="365" required v-model.number="tariff.min_days" /></label>
    <label>{{ t("catalogEditor.maxDays") }}<input class="field" type="number" :min="tariff.min_days" max="365" required v-model.number="tariff.max_days" /></label>
  </div>
</template>
