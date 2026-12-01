<script setup lang="ts">
const { t } = useI18n()
const { user, loadMe, logout } = useAuth()
const navOpen = ref(false)
const route = useRoute()

onMounted(async () => {
  await loadMe()
  if (!user.value || user.value.role !== "admin") navigateTo(useLocalePath()("/login"))
})

watch(() => route.fullPath, () => {
  navOpen.value = false
})

const links = [
  ["dashboard", "/admin"],
  ["orders", "/admin/orders"],
  ["customers", "/admin/customers"],
  ["products", "/admin/products"],
  ["pricing", "/admin/pricing"],
  ["history", "/admin/pricing/history"],
  ["packaging", "/admin/packaging"],
  ["shipping", "/admin/shipping"],
  ["wholesale", "/admin/wholesale"],
  ["export", "/admin/export"],
  ["payments", "/admin/payments"],
  ["tickets", "/admin/tickets"],
  ["notifications", "/admin/notifications"],
  ["faq", "/admin/faq"],
  ["articles", "/admin/articles"],
  ["categories", "/admin/categories"],
  ["pages", "/admin/pages"],
  ["homepage", "/admin/homepage"],
  ["users", "/admin/users"],
  ["roles", "/admin/roles"],
  ["permissions", "/admin/roles"],
  ["email", "/admin/email"],
  ["settings", "/admin/settings"],
  ["audit", "/admin/audit"],
]
</script>

<template>
  <div class="min-h-dvh min-w-0 bg-[var(--bg)] text-[var(--text)] lg:flex">
    <div class="flex items-center justify-between gap-3 border-b px-4 py-3 lg:hidden" style="border-color: var(--line); background: var(--bg-soft)">
      <button class="btn btn-ghost !px-3" :aria-expanded="navOpen" @click="navOpen = !navOpen">☰</button>
      <NuxtLinkLocale to="/" class="font-display truncate text-sm">{{ t('admin.backToSite') }}</NuxtLinkLocale>
      <span class="max-w-[40%] truncate text-xs">{{ user?.email }}</span>
    </div>
    <div
      v-if="navOpen"
      class="fixed inset-0 z-40 bg-[#1a1410]/40 lg:hidden"
      @click="navOpen = false"
    />
    <aside
      class="fixed inset-y-0 start-0 z-50 flex h-dvh w-[min(18rem,88vw)] flex-col overflow-y-auto border-e p-6 transition-transform duration-200 lg:sticky lg:top-0 lg:z-auto lg:h-dvh lg:w-64 lg:shrink-0 lg:translate-x-0 xl:w-72"
      :class="navOpen
        ? 'translate-x-0 pointer-events-auto'
        : '-translate-x-full pointer-events-none rtl:translate-x-full lg:pointer-events-auto lg:translate-x-0 rtl:lg:translate-x-0'"
      style="border-color: var(--line); background: var(--bg-soft)"
    >
      <p class="hidden font-display text-2xl lg:block">{{ t('nav.admin') }}</p>
      <NuxtLinkLocale to="/" class="btn btn-primary mt-4 w-full">{{ t('admin.backToSite') }}</NuxtLinkLocale>
      <nav class="grid flex-1 gap-1 overflow-y-auto text-sm lg:mt-6">
        <NuxtLinkLocale v-for="[key, to] in links" :key="to" :to="to" class="link-quiet min-h-11 rounded-xl px-3 py-2 hover:bg-[var(--surface)]">
          {{ t(`admin.${key}`) }}
        </NuxtLinkLocale>
      </nav>
      <button class="btn btn-ghost mt-4 w-full shrink-0" @click="logout().then(() => navigateTo(useLocalePath()('/')))">{{ t('nav.logout') }}</button>
    </aside>
    <div class="min-w-0 flex-1">
      <header class="hidden items-center justify-between border-b px-6 py-4 lg:flex" style="border-color: var(--line)">
        <NuxtLinkLocale to="/" class="btn btn-ghost !py-2 text-sm">{{ t('admin.backToSite') }}</NuxtLinkLocale>
        <span class="truncate text-sm">{{ user?.email }}</span>
      </header>
      <main class="mx-auto min-w-0 w-full max-w-[90rem] p-4 sm:p-6 xl:p-8"><slot /></main>
    </div>
    <AppToast />
  </div>
</template>
