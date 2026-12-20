<script setup lang="ts">
const model = defineModel<Record<string,string>>({required:true})
const { t } = useI18n()
const activities = ["individual","company","store","supermarket","hypermarket","restaurant","cafe","hotel","confectionery","wholesaler","distributor","importer","catering","organization","other"]
</script>
<template>
  <label v-for="key in ['entity','activity']" :key="key" class="text-sm">{{ t('commerce.'+key) }}
    <select :name="key" v-model="model[key]" class="field">
      <option v-for="option in key === 'entity' ? activities.slice(0,2) : activities" :key="option" :value="option">{{ t('commerce.'+option) }}</option>
    </select>
  </label>
  <label v-if="model.activity === 'other'">{{ t("commerce.description") }}<input required maxlength="240" class="field" v-model="model.description" /></label>
  <label class="text-sm">{{ t('wholesale.company') }}
    <input v-model="model.company" :required="model.entity === 'company'" maxlength="180" class="field mt-1" :placeholder="t('wholesale.company')" />
  </label>
</template>
