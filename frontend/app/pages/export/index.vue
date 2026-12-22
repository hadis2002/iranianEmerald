<script setup lang="ts">
const { t } = useI18n()
const localePath = useLocalePath()
const { user, loadMe } = useAuth()

onMounted(() => loadMe())

const requestHref = computed(() =>
  user.value
    ? localePath("/export/request")
    : localePath({ path: "/login", query: { redirect: "/export/request" } }),
)
</script>

<template>
  <div>
    <section class="bg-espresso-900 py-28 text-cream-50">
      <div class="container-page">
        <p class="section-kicker text-gold-200">{{ t('export.kicker') }}</p>
        <h1 class="mt-4 font-display">{{ t('export.title') }}</h1>
        <p class="mt-6 max-w-2xl text-cream-200">{{ t('export.intro') }}</p>
        <NuxtLink :to="requestHref" class="btn btn-primary mt-8">{{ t('export.request') }}</NuxtLink>
        <NuxtLinkLocale to="/delivery-rules" class="mt-5 block underline">{{t('delivery.title')}}</NuxtLinkLocale>
      </div>
    </section>
    <section class="container-page py-[clamp(3rem,5vw,5rem)] grid gap-6 min-[600px]:grid-cols-2 xl:grid-cols-4">
      <article v-for="n in 4" :key="n" class="card p-6">
        <p class="section-kicker">0{{ n }}</p>
        <p class="mt-3">{{ t(`export.p${n}`) }}</p>
      </article>
    </section>
  </div>
</template>
