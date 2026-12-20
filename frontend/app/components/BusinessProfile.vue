<script setup lang="ts">
const { t } = useI18n()
const { request } = useApi()
const { show } = useToast()
const busy = ref(false)
const form = ref<Record<string,string>>()
onMounted(async () => {
  try { form.value = await request("/api/v1/account/business") }
  catch { show(t("errors.offline"),"err") }
})
async function save() {
  busy.value = true
  try {
    await request("/api/v1/account/business",{method:"PUT",body:form.value})
    show(t("admin.saved"),"ok")
  } catch { show(t("errors.validation"),"err") }
  finally { busy.value = false }
}
</script>
<template>
  <details v-if="form" class="mt-5">
    <summary class="cursor-pointer font-medium">{{ t("commerce.business") }}</summary>
    <form class="mt-4 grid sm:grid-cols-2 gap-4" @submit.prevent="save">
      <BusinessFields v-model="form" />
      <label>{{ t('commerce.representative') }}<input class="field" maxlength="180" v-model="form.representative" /></label>
      <button class="btn btn-primary" :disabled="busy">{{ t("actions.save") }}</button>
    </form>
  </details>
</template>
