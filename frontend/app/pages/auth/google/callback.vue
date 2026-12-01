<script setup lang="ts">

definePageMeta({ layout: "auth" })



const { t } = useI18n()
const { authError } = useAuthErrors()

const { completeGoogleExchange, user, loadMe } = useAuth()

const localePath = useLocalePath()

const route = useRoute()

const error = ref("")



onMounted(async () => {

  const err = String(route.query.error || "")

  if (err) {

    await navigateTo(localePath({ path: "/login", query: { error: err } }), { replace: true })

    return

  }

  const code = String(route.query.code || "")

  if (!code) {

    error.value = t("auth.googleFailed")

    return

  }

  try {

    const data = await completeGoogleExchange(code)

    await loadMe()

    const u = user.value || data?.user

    if (u?.has_google && !u?.has_password) {

      await navigateTo(localePath("/account"), { replace: true })

      return

    }

    const role = u?.role

    await navigateTo(localePath(role === "admin" ? "/admin" : "/"), { replace: true })

  } catch (err: any) {
    error.value = authError(err, "google")
  }

})

</script>



<template>

  <div class="auth-page">

    <div class="auth-page__wrap container-page">

      <article class="auth-panel auth-panel--center">

        <AuthBrandHeader :title="t('auth.continueWithGoogle')" heading-id="google-callback-heading" :show-brand="true" />



        <div class="auth-body">

          <p v-if="!error" class="auth-muted-line">{{ t("loading") }}</p>

          <div v-else class="auth-alert auth-alert--error" role="alert">

            {{ error }}

          </div>

          <NuxtLinkLocale v-if="error" to="/login" class="btn btn-primary auth-submit inline-flex w-full justify-center">

            {{ t("nav.login") }}

          </NuxtLinkLocale>

        </div>

      </article>

    </div>

  </div>

</template>


