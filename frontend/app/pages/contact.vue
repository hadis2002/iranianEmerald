<script setup lang="ts">
const { t } = useI18n()
const { request } = useApi()
const sent = ref(false)
const form = reactive({ name: "", email: "", phone: "", subject: "", message: "" })

async function submit() {
  await request("/api/v1/contact", { method: "POST", body: form })
  sent.value = true
}
</script>

<template>
  <div class="container-page max-w-xl py-16">
    <h1 class="font-display text-5xl">{{ t('contact.title') }}</h1>
    <p class="mt-3 text-[var(--muted)]">{{ t('contact.body') }}</p>
    <p v-if="sent" class="card mt-8 p-6">{{ t('contact.sent') }}</p>
    <form v-else class="mt-8 space-y-4" @submit.prevent="submit">
      <input v-model="form.name" required class="field" :placeholder="t('checkout.firstName')" />
      <input v-model="form.email" type="email" required class="field" :placeholder="t('checkout.email')" />
      <input v-model="form.subject" required class="field" :placeholder="t('support.subject')" />
      <textarea v-model="form.message" required class="field" :placeholder="t('support.message')" />
      <button class="btn btn-primary">{{ t('actions.send') }}</button>
    </form>
  </div>
</template>
