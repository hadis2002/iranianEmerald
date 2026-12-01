<script setup lang="ts">
const { t, locale } = useI18n()
const { request } = useApi()
const { user } = useAuth()
const { data: faqs } = await useLocaleAsyncData("support-faq", (loc) => request<any[]>("/api/v1/faq", { query: { locale: loc } }).catch(() => []))
const question = ref("")
const answer = ref<any>(null)

async function ask() {
  answer.value = await request("/api/v1/faq/ask", { method: "POST", body: { question: question.value, locale: locale.value } })
}
</script>

<template>
  <div class="container-page py-16">
    <h1 class="font-display text-5xl">{{ t('support.title') }}</h1>
    <p class="mt-3 text-sm text-[var(--muted)]">{{ t('support.disclaimer') }}</p>
    <form class="mt-8 flex flex-col gap-3 sm:flex-row" @submit.prevent="ask">
      <input v-model="question" class="field min-w-0 flex-1" :placeholder="t('support.ask')" />
      <button class="btn btn-primary shrink-0">{{ t('actions.send') }}</button>
    </form>
    <p v-if="answer?.answered" class="card mt-6 p-6">{{ answer.faq.answer }}</p>
    <div v-else-if="answer && !answer.answered" class="card mt-6 p-6">
      <p>{{ t('support.noAnswer') }}</p>
      <NuxtLinkLocale v-if="user" to="/tickets" class="btn btn-primary mt-4">{{ t('actions.createTicket') }}</NuxtLinkLocale>
      <NuxtLinkLocale v-else to="/login" class="btn btn-primary mt-4">{{ t('nav.login') }}</NuxtLinkLocale>
    </div>
    <div class="mt-12 space-y-4">
      <details v-for="item in faqs || []" :key="item.id" class="border-b py-3" style="border-color: var(--line)">
        <summary>{{ item.question }}</summary>
        <p class="mt-2 text-sm text-[var(--muted)]">{{ item.answer }}</p>
      </details>
    </div>
  </div>
</template>
