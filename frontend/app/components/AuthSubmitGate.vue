<script setup lang="ts">
withDefaults(
  defineProps<{
    titleKey?: string
    hintKey?: string
  }>(),
  {
    titleKey: "auth.signInToSubmit",
    hintKey: "auth.signInToSubmitHint",
  },
)

const { t } = useI18n()
const localePath = useLocalePath()
const { pathForRedirectQuery } = useLoginRedirect()

const redirectPath = computed(() => pathForRedirectQuery())

const loginTo = computed(() =>
  localePath({
    path: "/login",
    query: { redirect: redirectPath.value },
  }),
)

const registerTo = computed(() =>
  localePath({
    path: "/register",
    query: { redirect: redirectPath.value },
  }),
)
</script>

<template>
  <div class="auth-submit-gate card mx-auto max-w-lg p-8 sm:p-10" role="region" :aria-label="t(titleKey)">
    <h2 class="font-display text-center text-2xl leading-snug sm:text-3xl">{{ t(titleKey) }}</h2>
    <p class="auth-submit-gate__hint mt-4 text-center text-sm leading-relaxed text-[var(--muted)]">
      {{ t(hintKey) }}
    </p>
    <div class="mt-8 flex flex-col gap-3 sm:flex-row sm:justify-center">
      <NuxtLink :to="loginTo" class="btn btn-primary w-full sm:w-auto">{{ t("nav.login") }}</NuxtLink>
      <NuxtLink :to="registerTo" class="btn btn-ghost w-full sm:w-auto">{{ t("nav.register") }}</NuxtLink>
    </div>
  </div>
</template>
