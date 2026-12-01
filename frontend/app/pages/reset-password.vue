<script setup lang="ts">
definePageMeta({ layout: "auth" })

const { t } = useI18n()
const { authError } = useAuthErrors()
const { request } = useApi()
const localePath = useLocalePath()
const route = useRoute()
const password = ref("")
const confirm = ref("")
const error = ref("")
const loading = ref(false)

const resetToken = computed(() => {
  const raw = route.query.token
  const value = Array.isArray(raw) ? raw[0] : raw
  return String(value || "")
})

async function submit() {
  if (password.value !== confirm.value) {
    error.value = t("auth.passwordMismatch")
    return
  }
  loading.value = true
  error.value = ""
  try {
    await request("/api/v1/auth/reset-password", { method: "POST", body: { token: resetToken.value, password: password.value } })
    await navigateTo(localePath({ path: "/login", query: { reset: "1" } }), { replace: true })
  } catch (err: any) {
    error.value = authError(err, "reset")
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="auth-page">
    <div class="auth-page__wrap container-page">
      <article class="auth-panel">
        <AuthBrandHeader :title="t('auth.resetTitle')" heading-id="reset-heading" />

        <div class="auth-body">
          <div v-if="!resetToken" class="auth-alert auth-alert--error" role="alert">
            {{ t("auth.resetMissingToken") }}
          </div>
          <form v-else class="auth-form" @submit.prevent="submit">
            <AppPasswordField v-model="password" :label="t('auth.newPassword')" name="password" autocomplete="new-password" :minlength="8" :invalid="!!error" />
            <AppPasswordField v-model="confirm" :label="t('auth.confirmPassword')" name="confirm" autocomplete="new-password" :minlength="8" :invalid="!!error" />
            <div v-if="error" class="auth-alert auth-alert--error" role="alert">
              {{ error }}
            </div>
            <button type="submit" class="btn btn-primary auth-submit" :disabled="loading" :aria-busy="loading">
              <span v-if="loading" class="auth-spinner" aria-hidden="true" />
              <span>{{ loading ? t("loading") : t("actions.save") }}</span>
            </button>
          </form>
        </div>
      </article>
    </div>
  </div>
</template>
