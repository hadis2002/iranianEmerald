<script setup lang="ts">
const version = defineModel<number | null>()
const { t } = useI18n()
const { data, error, refresh } = usePublication()
watch(() => data.value?.version, () => { version.value = null })
</script>
<template>
  <div class="my-4 space-y-2 text-sm leading-6">
    <p>{{ t("commerce.summary") }}</p>
    <template v-if="data">
      <NuxtLinkLocale target="_blank" rel="noopener" class="underline" :to="'/terms?version=' + data.version">{{ t("commerce.terms") }} · {{ t("commerce.version") }} {{ data.version }}</NuxtLinkLocale>
      <label class="flex items-start gap-2"><input type="checkbox" class="mt-1" data-testid="terms-consent" required
        :checked="version === data.version" @change="version = ($event.target as HTMLInputElement).checked ? data.version : null" /> {{ t("commerce.agreed") }}</label>
    </template>
    <button v-else-if="error" type="button" class="btn btn-ghost" @click="refresh()">{{ t("errors.offline") }}</button>
    <p v-else>{{ t("loading") }}</p>
  </div>
</template>
