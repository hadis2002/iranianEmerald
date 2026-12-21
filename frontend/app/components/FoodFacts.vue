<script setup lang="ts">
const { t, locale } = useI18n()
const props = defineProps<{ content: any }>()
const label = computed(() => props.content.labels[locale.value])
</script>
<template>
  <section class="card p-6 space-y-4 break-words">
    <h2 class="font-display text-2xl">{{ t("commerce.food") }}</h2>
    <p>{{ content.terms[locale].safety }}</p>
    <dl class="grid sm:grid-cols-2 gap-4">
      <template v-for="key in ['producer','origin','ingredients','allergens']" :key="key">
        <div v-if="label[key]"><dt class="font-medium">{{ t('commerce.'+key) }}</dt><dd class="whitespace-pre-wrap">{{ label[key] }}</dd></div>
      </template>
    </dl>
    <details class="rounded-2xl border border-[var(--line)] p-4" open>
      <summary class="cursor-pointer font-medium">{{ t('commerce.storage') }}</summary>
      <dl class="grid sm:grid-cols-2 gap-4 mt-4">
      <template v-for="key in ['storage','handling','permits','contact']" :key="key"><div v-if="label[key]"><dt class="font-medium">{{ t('commerce.'+key) }}</dt><dd class="whitespace-pre-wrap">{{ label[key] }}</dd></div></template>
      <template v-for="key in [...durationKeys,'customs_code']" :key="key">
        <div v-if="content[key] != null && content[key] !== ''"><dt>{{ t('commerce.'+key) }}</dt><dd>{{ content[key] }}</dd></div>
      </template>
      </dl>
    </details>
    <template v-if="nutrientKeys.some(key => content.nutrition[key] != null)">
      <h3 class="font-medium">{{ t('commerce.nutrition') }}</h3>
      <dl class="grid gap-3 sm:grid-cols-4">
        <template v-for="key in nutrientKeys" :key="key"><div v-if="content.nutrition[key] != null"><dt>{{ t('commerce.'+key) }}</dt><dd>{{ content.nutrition[key] }}</dd></div></template>
      </dl>
    </template>
  </section>
</template>
