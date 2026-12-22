<script setup lang="ts">
const { t } = useI18n()
const { request } = useApi()
const purpose = ref('')
const country = ref('IR')
const ready=ref(false)
const { data: countries, error: countriesError, status, refresh } = await useLocaleAsyncData('entry-countries', loc => request<{countries:any[]}>('/api/v1/locations/countries', {query:{locale:loc}}).then(data => data.countries))
onMounted(() => {ready.value=true; if(!countries.value?.length) void refresh() })
const path = computed(() => purpose.value === 'export' ? '/export/request' : purpose.value === 'business' ? '/wholesale/request' : country.value === 'IR' ? '/product' : '/wholesale/request?channel=retail')
const href = computed(() => ({path:path.value.split('?')[0], query:{country:country.value, ...(purpose.value === 'personal' && country.value !== 'IR' ? {channel:'retail'} : {})}}))
</script>
<template>
  <section class="container-page section-y" aria-labelledby="purchase-entry-title">
    <p class="section-kicker">{{ t('brand.name') }}</p><h2 id="purchase-entry-title" class="font-display mt-3">{{ t('neg.entryTitle') }}</h2><p class="mt-4 text-[var(--muted)]">{{ t('neg.entryIntro') }}</p>
    <div class="mt-8 grid gap-4 md:grid-cols-3">
      <button v-for="(item,index) in ['personal','business','export']" :key="item" type="button" :disabled="!ready" class="card p-6 text-start transition hover:border-[var(--accent)] focus-visible:outline focus-visible:outline-2" :aria-pressed="purpose===item" :style="purpose===item ? {borderColor:'var(--accent)'} : {}" @click="purpose=item">
        <span class="section-kicker">0{{ index+1 }}</span><strong class="block font-display text-2xl mt-5">{{ t('neg.'+item) }}</strong><span class="block text-sm mt-3 text-[var(--muted)]">{{ t('neg.'+item+'Hint') }}</span>
      </button>
    </div>
    <div v-if="purpose" class="card mt-5 flex flex-wrap items-end gap-4 p-6">
      <label class="grow">{{ t('neg.destination') }}<select v-model="country" class="field mt-2" data-testid="entry-country" :disabled="status==='pending' || !countries?.length"><option v-if="status==='pending'" value="IR">{{ t('loading') }}</option><option v-for="item in countries" :key="item.code" :value="item.code" :disabled="purpose==='export' && item.code==='IR'">{{ item.name }}</option></select></label>
      <p v-if="countriesError" role="alert">{{ t('errors.offline') }} <button class="underline" @click="refresh()">{{ t('actions.retry') }}</button></p>
      <NuxtLinkLocale v-if="countries?.some(item=>item.code===country) && (purpose!=='export' || country!=='IR')" :to="href" class="btn btn-primary">{{ t('neg.continue') }} <span aria-hidden="true">↗</span></NuxtLinkLocale>
    </div>
  </section>
</template>
