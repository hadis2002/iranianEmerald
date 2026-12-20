<script setup lang="ts">
const { request } = useApi()
const { t } = useI18n()
const alerts = useAlert()
const { show } = useToast()
const draft = ref<Record<string, any>>()
const reviewed = ref(false)
const busy = ref(false)
const path = "/api/v1/admin/receiving"
const groups = {
  bank_enabled: ["name", "holder", "card_number", "sheba"],
  crypto_enabled: ["asset", "network", "address", "confirmations", "instructions"],
}
async function load(event: Event) {
  if (draft.value || !(event.target as HTMLDetailsElement).open) return
  try { draft.value = await request(path) }
  catch { show(t("errors.offline"), "err") }
}
async function save() {
  if (!draft.value || !reviewed.value || busy.value || !await alerts.confirm(t("receiving.check"))) return
  busy.value = true
  try {
    draft.value = await request(path, { method: "PUT", body: { reviewed: true, data: draft.value } })
    reviewed.value = false
    show(t("admin.saved"), "ok")
  } catch (error: any) {
    show(t(error.status === 409 ? "receiving.conflict" : "errors.validation"), "err")
  } finally { busy.value = false }
}
</script>
<template>
  <details data-testid="receiving-settings" class="card my-4 p-5" @toggle="load">
    <summary class="cursor-pointer">{{ t("receiving.title") }}</summary>
    <form v-if="draft" class="grid gap-4 mt-4" @submit.prevent="save">
      <p>{{ t("receiving.notice") }}</p>
      <label v-for="name in ['seller','safety']" :key="name">{{ t("receiving."+name) }}
        <textarea v-model.trim="draft[name]" class="field" required @input="reviewed = false" />
      </label>
      <fieldset v-for="(fields,key) in groups" :key="key" class="grid gap-3 md:grid-cols-2" @input="reviewed = false">
        <label class="md:col-span-2"><input type="checkbox" v-model="draft[key]" /> {{ t("receiving."+key) }}</label>
        <label v-for="field in fields" :key="field">{{ t("receiving."+field) }}
          <input v-model="draft[field]" class="field" autocomplete="off" dir="auto" :name="field"
            :type="field==='confirmations' ? 'number' : 'text'" :min="draft[key] ? 1 : 0"
            :required="draft[key] && !['instructions','sheba'].includes(field)" />
        </label>
      </fieldset>
      <label><input v-model="reviewed" type="checkbox" required /> {{ t("receiving.check") }}</label>
      <button class="btn btn-primary" :disabled="busy || !reviewed">{{ t("actions.save") }}</button>
    </form>
  </details>
</template>
