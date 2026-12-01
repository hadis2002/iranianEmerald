<script setup lang="ts">
definePageMeta({ layout: "auth" })

const { t, locale } = useI18n()
const { authError } = useAuthErrors()
const { afterAuthHome } = useLoginRedirect()
const { register, user, loadMe, loginWithGoogle } = useAuth()
const localePath = useLocalePath()
const form = reactive({ email: "", password: "", confirm: "", first_name: "", last_name: "", phone: "", locale: "fa" })
const error = ref("")
const fields = ref<Record<string, string>>({})
const loading = ref(false)
form.locale = locale.value

onMounted(async () => {
  await loadMe()
  if (user.value) {
    await navigateTo(afterAuthHome(user.value.role), { replace: true })
  }
})

function invalid(name: string) {
  return !!fields.value[name]
}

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
  fields.value = {}
  if (form.password !== form.confirm) {
    error.value = t("auth.passwordMismatch")
    loading.value = false
    return
  }
  try {
    const data = await register({
      email: form.email,
      password: form.password,
      first_name: form.first_name,
      last_name: form.last_name,
      phone: form.phone,
      locale: form.locale,
    })
    await navigateTo(afterAuthHome(data?.user?.role || "customer"), { replace: true })
  } catch (err: any) {
    error.value = authError(err, "register")
    fields.value = { ...(err.fields || {}) }
    if (err.field) fields.value[err.field] = "1"
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-page__wrap container-page">
      <article class="auth-panel">
        <AuthBrandHeader :title="t('auth.registerTitle')" heading-id="register-heading" />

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
              <label class="auth-label" for="register-first-name">{{ t("checkout.firstName") }}</label>
              <input
                id="register-first-name"
                v-model="form.first_name"
                name="first_name"
                required
                class="field"
                :class="{ 'field-invalid': invalid('first_name') }"
                :disabled="loading"
              />
            </div>
            <div class="auth-field">
              <label class="auth-label" for="register-last-name">{{ t("checkout.lastName") }}</label>
              <input
                id="register-last-name"
                v-model="form.last_name"
                name="last_name"
                required
                class="field"
                :disabled="loading"
              />
            </div>
            <div class="auth-field">
              <label class="auth-label" for="register-email">{{ t("checkout.email") }}</label>
              <input
                id="register-email"
                v-model="form.email"
                name="email"
                type="email"
                autocomplete="email"
                required
                class="field"
                :class="{ 'field-invalid': invalid('email') }"
                :disabled="loading"
              />
            </div>
            <AppPasswordField
              v-model="form.password"
              :label="t('auth.password')"
              name="password"
              autocomplete="new-password"
              :minlength="8"
              :invalid="!!error && !fields.email"
            />
            <AppPasswordField
              v-model="form.confirm"
              :label="t('auth.confirmPassword')"
              name="confirm"
              autocomplete="new-password"
              :minlength="8"
              :invalid="!!error"
            />

            <div v-if="error" class="auth-alert auth-alert--error" role="alert">
              {{ error }}
            </div>

            <button type="submit" class="btn btn-primary auth-submit" data-testid="register-submit" :disabled="loading" :aria-busy="loading">
              <span v-if="loading" class="auth-spinner" aria-hidden="true" />
              <span>{{ loading ? t("loading") : t("nav.register") }}</span>
            </button>
          </form>
        </div>

        <p class="auth-footer auth-muted-line">
          {{ t("auth.hasAccount") }}
          <NuxtLinkLocale to="/login" class="auth-link auth-link--accent">{{ t("nav.login") }}</NuxtLinkLocale>
        </p>
      </article>
    </div>
  </div>
</template>
