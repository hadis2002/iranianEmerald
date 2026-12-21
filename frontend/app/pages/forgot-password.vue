<script setup lang="ts">
definePageMeta({ layout: "auth" })

const { t } = useI18n()
const { authError } = useAuthErrors()
const { request } = useApi()
const email = ref("")
const sent = ref(false)
const loading = ref(false)
const error = ref("")
const devToken = ref("")
const emailSent = ref(false)
const delivery = ref("")
const ready = ref(false)
onMounted(() => { ready.value = true })

async function submit() {
  loading.value = true
  error.value = ""
  sent.value = false
  devToken.value = ""
  try {
    const data: any = await request("/api/v1/auth/forgot-password", { method: "POST", body: { email: email.value } })
    sent.value = true
    emailSent.value = !!data.email_sent
    delivery.value = String(data.delivery || "")
    if (data.reset_token) devToken.value = data.reset_token
  } catch (err: any) {
    error.value = authError(err, "forgot")
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-page__wrap container-page">
      <article class="auth-panel">
        <AuthBrandHeader :title="t('auth.forgotTitle')" heading-id="forgot-heading" />

        <div class="auth-body">
          <form v-if="!sent" class="auth-form" @submit.prevent="submit">
            <div class="auth-field">
              <label class="auth-label" for="forgot-email">{{ t("checkout.email") }}</label>
              <input
                id="forgot-email"
                v-model="email"
                type="email"
                name="email"
                required
                class="field"
                :class="{ 'field-invalid': !!error }"
                autocomplete="email"
                :disabled="loading || !ready"
              />
            </div>
            <div v-if="error" class="auth-alert auth-alert--error" role="alert">
              {{ error }}
            </div>
            <button
              type="submit"
              class="btn btn-primary auth-submit"
              data-testid="forgot-submit"
              :disabled="loading || !ready"
              :aria-busy="loading"
            >
              <span v-if="loading" class="auth-spinner" aria-hidden="true" />
              <span>{{ loading ? t("loading") : t("auth.forgotTitle") }}</span>
            </button>
          </form>

          <div v-else class="auth-success-block" data-testid="forgot-success">
            <p class="auth-alert auth-alert--success">{{ t("auth.resetSent") }}</p>
            <p class="auth-muted-line">{{ t("auth.resetSentHint") }}</p>
            <p v-if="delivery === 'mailpit'" class="auth-alert auth-alert--success">{{ t("auth.localSinkHint") }}</p>
            <NuxtLinkLocale
              v-if="devToken && !emailSent"
              :to="{ path: '/reset-password', query: { token: devToken } }"
              class="btn btn-ghost inline-flex w-full justify-center"
              data-testid="open-reset"
            >
              {{ t("auth.openReset") }}
            </NuxtLinkLocale>
          </div>
        </div>

        <p class="auth-footer">
          <NuxtLinkLocale to="/login" class="auth-link">{{ t("nav.login") }}</NuxtLinkLocale>
        </p>
      </article>
    </div>
  </div>
</template>
