<script setup lang="ts">
definePageMeta({ layout: "auth" })

const { t, locale } = useI18n()
const { authError } = useAuthErrors()
const { afterAuthHome } = useLoginRedirect()
const { user, loadMe, login, loginWithGoogle } = useAuth()
const localePath = useLocalePath()
const route = useRoute()
const email = ref("")
const password = ref("")
const error = ref("")
const loading = ref(false)
const resetNotice = computed(() => String(route.query.reset || "") === "1")

const oauthError = computed(() => {
  const code = String(route.query.error || "")
  if (!code) return ""
  if (code === "access_denied") return t("auth.googleCancelled")
  if (code === "invalid_oauth_state") return t("auth.googleStateInvalid")
  if (code === "google_account_conflict") return t("auth.googleAccountConflict")
  if (code === "google_link_required") return t("auth.googleLinkRequired")
  if (code === "google_auth_not_configured") return t("auth.googleNotConfigured")
  return t("auth.googleFailed")
})

onMounted(async () => {
  await loadMe()
  if (user.value) {
    await navigateTo(afterAuthHome(user.value.role), { replace: true })
  }
})

async function continueWithGoogle() {
  loading.value = true
  error.value = ""
  try {
    await loginWithGoogle(locale.value)
  } catch (err: any) {
    error.value = authError(err, "google")
    loading.value = false
  }
}

async function submit() {
  loading.value = true
  error.value = ""
  try {
    const data = await login(email.value, password.value)
    await navigateTo(afterAuthHome(data.user.role))
  } catch (err: any) {
    error.value = authError(err, "login")
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-page__wrap container-page">
      <article class="login-page__card auth-panel" aria-labelledby="login-heading">
        <AuthBrandHeader :title="t('auth.loginTitle')" heading-id="login-heading" />

        <div v-if="resetNotice" class="auth-alert auth-alert--success" role="status" data-testid="reset-success">
          {{ t("auth.resetDone") }}
        </div>
        <div v-if="oauthError" class="auth-alert auth-alert--error" role="alert" data-testid="oauth-error">
          {{ oauthError }}
        </div>

        <div class="auth-body">
          <AuthGoogleButton
            :loading="loading"
            :label="t('auth.continueWithGoogle')"
            :loading-label="t('loading')"
            @click="continueWithGoogle"
          />

          <AuthOrDivider :label="t('auth.orDivider')" />

          <form class="auth-form" @submit.prevent="submit">
            <div class="auth-field">
              <label class="auth-label" for="login-email">{{ t("checkout.email") }}</label>
              <input
                id="login-email"
                v-model="email"
                name="email"
                type="email"
                autocomplete="username"
                required
                class="field"
                :class="{ 'field-invalid': !!error }"
                :disabled="loading"
                :aria-invalid="!!error"
              />
            </div>

            <AppPasswordField
              v-model="password"
              :label="t('auth.password')"
              name="password"
              autocomplete="current-password"
              :minlength="undefined"
              :invalid="!!error"
            />

            <div v-if="error" class="auth-alert auth-alert--error" role="alert">
              {{ error }}
            </div>

            <button type="submit" class="btn btn-primary auth-submit" :disabled="loading" :aria-busy="loading">
              <span v-if="loading" class="auth-spinner" aria-hidden="true" />
              <span>{{ loading ? t("loading") : t("nav.login") }}</span>
            </button>
          </form>
        </div>

        <footer class="auth-page__footer">
          <NuxtLinkLocale to="/forgot-password" class="auth-link">{{ t("auth.forgot") }}</NuxtLinkLocale>
          <p class="auth-muted-line">
            {{ t("auth.noAccount") }}
            <NuxtLinkLocale to="/register" class="auth-link auth-link--accent">{{ t("nav.register") }}</NuxtLinkLocale>
          </p>
        </footer>
      </article>
    </div>
  </div>
</template>
