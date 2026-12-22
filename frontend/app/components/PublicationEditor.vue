<script setup lang="ts">
const { t, locale } = useI18n()
const { request } = useApi()
const { show } = useToast()
const alerts = useAlert()
const { data, refresh } = usePublication()
const language = ref(locale.value)
const draft = ref<any>()
const documentNames = {
  proforma:"trade.proforma", invoice:"trade.invoice", contract:"workflow.contract", packing:"packing.title",
} as const
const approved = ref(false)
const busy = ref(false)
watch(data, value => {
  if (value) {draft.value = JSON.parse(JSON.stringify(value));draft.value.content.media||=[]}
}, { immediate:true })
async function publish() {
  if (busy.value || !approved.value || !await alerts.confirm(t("commerce.publish"))) return
  busy.value = true
  const { version, content } = draft.value
  for (const [fields,keys] of [[content, durationKeys],[content.minimum_g, markets],[content.nutrition, nutrientKeys]]) {
    for (const key of keys) if (fields[key] === "") fields[key] = null
  }
  try {
    await request("/api/v1/admin/publications", {method:"POST",body:{previous:version, content, reviewed:true}})
    approved.value = false
    await refresh()
    show(t("admin.saved"),"ok")
  } catch { show(t("trade.failed"),"err") }
  finally { busy.value = false }
}
</script>
<template>
  <details data-testid="publication-settings" v-if="draft" class="card p-6 my-5">
    <summary class="font-medium cursor-pointer">{{ t("commerce.terms") }} · {{ t("commerce.food") }} · {{ t("commerce.version") }} {{ draft.version }}</summary>
    <form class="mt-5 grid gap-4 sm:grid-cols-2" @submit.prevent="publish">
      <select class="field sm:col-span-2" :aria-label="t('documentCopy.language')" v-model="language">
        <option v-for="lang in ['fa','en','ar','tr']" :key="lang">{{ lang }}</option>
      </select>
      <label v-for="(_,key) in draft.content.terms[language]" :key="key">{{ t(policyTitle(String(key))) }}
        <textarea required class="field" rows="5" minlength="15" :dir="['fa','ar'].includes(language) ? 'rtl':'ltr'" v-model="draft.content.terms[language][key]" />
      </label>
      <h2 class="sm:col-span-2 font-semibold">{{ t("documentCopy.templates") }}</h2>
      <fieldset v-for="(key,kind) in documentNames" :key="kind" class="grid gap-2 min-w-0">
        <legend class="font-medium">{{ t(key) }}</legend>
        <label>{{ t("documentCopy.heading") }}
          <input class="field" dir="auto" :name="kind+'-heading'" maxlength="120" pattern="[^<>]*" v-model="draft.content.templates[language][kind].heading" />
        </label>
        <label>{{ t("documentCopy.footer") }}
          <textarea class="field" dir="auto" :name="kind+'-footer'" maxlength="500" v-model="draft.content.templates[language][kind].footer" />
        </label>
      </fieldset>
      <h2 class="sm:col-span-2 font-semibold">{{ t("commerce.food") }}</h2>
      <MediaEditor v-model="draft.content.media" />
      <label v-for="key in labelKeys" :key="key">{{ t("commerce."+key) }}
        <textarea class="field" dir="auto" v-model="draft.content.labels[language][key]" />
      </label>
      <label v-for="key in durationKeys" :key="key">{{ t("commerce."+key) }}<input class="field" type="number" min="0" v-model.number="draft.content[key]"/></label>
      <label>{{ t("commerce.customs_code") }}<input class="field" inputmode="numeric" v-model="draft.content.customs_code"/></label>
      <h2 class="sm:col-span-2 font-semibold">{{ t("commerce.nutrition") }}</h2>
      <label v-for="key in nutrientKeys" :key="key">{{ t("commerce."+key) }}<input class="field" type="number" min="0" step="any" v-model.number="draft.content.nutrition[key]"/></label>
      <h2 class="sm:col-span-2 font-semibold">{{ t("commerce.minimum_g") }}</h2>
      <label v-for="key in markets" :key="key">{{ t("trade."+key) }}<input class="field" type="number" min="1" v-model.number="draft.content.minimum_g[key]"/></label>
      <label class="sm:col-span-2"><input v-model="approved" type="checkbox" required /> {{ t("commerce.reviewed") }}</label>
      <button class="btn btn-primary" :disabled="busy || !approved">{{ t("commerce.publish") }}</button>
    </form>
  </details>
</template>
