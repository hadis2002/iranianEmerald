<script setup lang="ts">
const { t } = useI18n()
const localePath = useLocalePath()
const { user, loadMe } = useAuth()

onMounted(() => loadMe())

const requestHref = computed(() =>
  user.value
    ? localePath("/wholesale/request")
    : localePath({ path: "/login", query: { redirect: "/wholesale/request" } }),
)
</script>

<template>
  <div>
    <section class="relative overflow-hidden py-28">
      <img src="/media/home/heritage.jpg.webp" alt="" class="absolute inset-0 h-full w-full object-cover" />
      <div class="absolute inset-0 bg-[#1a1410]/65" />
      <div class="container-page relative text-cream-50">
        <p class="section-kicker text-gold-200">{{ t('wholesale.kicker') }}</p>
        <h1 class="mt-4 font-display">{{ t('wholesale.title') }}</h1>
        <p class="mt-6 max-w-2xl text-lg text-cream-200">{{ t('wholesale.intro') }}</p>
        <NuxtLink :to="requestHref" class="btn btn-primary mt-8">{{ t('wholesale.request') }}</NuxtLink>
      </div>
    </section>
    <section class="container-page grid gap-8 py-[clamp(3rem,5vw,5rem)] min-[600px]:grid-cols-2 lg:grid-cols-3">
      <article class="card p-6" v-for="n in 3" :key="n">
        <p class="section-kicker">0{{ n }}</p>
        <p class="mt-3">{{ t(`export.p${n}`) }}</p>
      </article>
    </section>
  </div>
</template>
