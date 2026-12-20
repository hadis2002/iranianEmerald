<script setup lang="ts">

withDefaults(

  defineProps<{

    showFooter?: boolean

  }>(),

  { showFooter: true },

)



const { t, locale, locales } = useI18n()

const { user, authStatus, logout } = useAuth()

const { hydrated, cartLineCount } = useCart()

const mounted = ref(false)
onMounted(() => { mounted.value = true })

const colorMode = useColorMode()

const open = ref(false)

const route = useRoute()



const cartCountLabel = computed(() => {
  if (!mounted.value || !hydrated.value) return null
  return cartLineCount()
})



watch(() => route.fullPath, () => {

  open.value = false

})



const isLoggedIn = computed(() => mounted.value && authStatus.value === "user" && !!user.value)



const localeList = computed(() => locales.value as { code: string; name: string }[])

const localeOptions = computed(() => localeList.value.map((item) => ({ value: item.code, label: item.name })))

const themeOptions = computed(() => [

  { value: "light", label: t("theme.light") },

  { value: "dark", label: t("theme.dark") },

  { value: "system", label: t("theme.system") },

])



function changeLocale(code: string) {

  if (!code) return

  const cookie = useCookie<string>("damghan-lang")

  cookie.value = code

  const switchLocalePath = useSwitchLocalePath()

  const next = switchLocalePath(code) || (code === "fa" ? "/" : `/${code}`)

  if (!import.meta.client) return

  document.documentElement.setAttribute("lang", code)

  document.documentElement.setAttribute("dir", code === "fa" || code === "ar" ? "rtl" : "ltr")

  const current = window.location.pathname

  if (current === next || (code === "fa" && current === "/")) return

  window.location.assign(next)

}



function changeTheme(value: string) {

  colorMode.preference = value

  if (value !== "system") colorMode.value = value

  if (!import.meta.client) return

  const dark = value === "dark" || (value === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches)

  document.documentElement.classList.toggle("dark", dark)

  document.documentElement.classList.toggle("light", !dark)

}



function friendlyError(err: any) {

  const map: Record<string, string> = {

    unauthorized: t("errors.auth"),

    forbidden: t("errors.forbidden"),

    not_found: t("errors.notFound"),

    validation_error: t("errors.validation"),

    rate_limited: t("errors.rate"),

    unavailable: t("errors.offline"),

  }

  return map[err?.code] || err?.message || t("errors.generic")

}



provide("friendlyError", friendlyError)

</script>



<template>

  <div class="min-h-dvh flex min-w-0 flex-col bg-[var(--bg)] text-[var(--text)]">

    <a href="#main" class="sr-only focus:not-sr-only focus:absolute focus:top-2 focus:start-2 btn btn-primary">{{ t('nav.skip') }}</a>

    <header class="sticky top-0 z-40 border-b backdrop-blur-md" style="border-color: var(--line); background: color-mix(in srgb, var(--bg) 88%, transparent);">

      <div class="container-page flex min-w-0 items-center justify-between gap-2 py-3 sm:gap-4 sm:py-4">

        <NuxtLinkLocale to="/" class="flex min-w-0 items-center gap-2 sm:gap-3">

          <img src="/brand-mark.svg" alt="" width="36" height="36" class="h-9 w-9 shrink-0 rounded-xl" />

          <span class="font-display truncate text-lg leading-none sm:text-xl">{{ t('brand.name') }}</span>

        </NuxtLinkLocale>

        <nav class="hidden items-center gap-4 text-sm lg:flex 2xl:gap-6" aria-label="Main">

          <NuxtLinkLocale to="/product" class="link-quiet">{{ t('nav.product') }}</NuxtLinkLocale>

          <NuxtLinkLocale to="/wholesale" class="link-quiet">{{ t('nav.wholesale') }}</NuxtLinkLocale>

          <NuxtLinkLocale to="/export" class="link-quiet">{{ t('nav.export') }}</NuxtLinkLocale>

          <NuxtLinkLocale to="/articles" class="link-quiet">{{ t('nav.articles') }}</NuxtLinkLocale>

          <NuxtLinkLocale to="/about" class="link-quiet">{{ t('nav.about') }}</NuxtLinkLocale>

        </nav>

        <div class="flex min-w-0 shrink-0 items-center gap-1 sm:gap-2">

          <HeaderPreferences />

          <NuxtLinkLocale

            to="/cart"

            class="header-cart"

            data-testid="nav-cart"

            :aria-label="t('nav.cart')"

          >

            <svg viewBox="0 0 20 20" fill="none" aria-hidden="true">
              <path d="M2.75 3.5h1.5l1.4 8.05a1.5 1.5 0 0 0 1.48 1.24h7.12a1.5 1.5 0 0 0 1.45-1.12l1.05-4.17H5.05M7.5 16.25h.01M14 16.25h.01" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
            <span v-if="cartCountLabel" class="header-cart__badge">{{ cartCountLabel > 9 ? '9+' : cartCountLabel }}</span>

          </NuxtLinkLocale>

          <div v-if="isLoggedIn" class="hidden md:block"><NotificationBell /></div>
          <AuthNavActions variant="bar" />

          <button class="header-menu-toggle lg:hidden" data-testid="menu-toggle" :aria-expanded="open" :aria-label="t('nav.quickActions')" @click="open = !open">
            <svg v-if="!open" viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M3.5 5.5h13M3.5 10h13M3.5 14.5h13" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" /></svg>
            <svg v-else viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="m5 5 10 10M15 5 5 15" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" /></svg>
          </button>

        </div>

      </div>

      <Transition name="mobile-menu">
      <div v-if="open" class="mobile-menu-panel lg:hidden border-t px-4 py-4 space-y-1" style="border-color: var(--line)">

        <div class="mb-3 flex flex-wrap gap-2 md:hidden">

          <AppSelect

            class="min-w-0 flex-1"

            size="sm"

            :model-value="locale"

            :options="localeOptions"

            @update:model-value="changeLocale"

          />

          <AppSelect

            class="min-w-0 flex-1"

            size="sm"

            :model-value="mounted ? colorMode.preference : 'system'"

            :options="themeOptions"

            @update:model-value="changeTheme"

          />

        </div>

        <p class="px-0.5 pb-1 text-xs font-medium uppercase tracking-wide text-[var(--muted)]">{{ t('nav.home') }}</p>

        <NuxtLinkLocale to="/product" class="block min-h-11 py-2.5" @click="open=false">{{ t('nav.product') }}</NuxtLinkLocale>

        <NuxtLinkLocale to="/wholesale" class="block min-h-11 py-2.5" data-testid="nav-wholesale" @click="open=false">{{ t('nav.wholesale') }}</NuxtLinkLocale>

        <NuxtLinkLocale to="/export" class="block min-h-11 py-2.5" @click="open=false">{{ t('nav.export') }}</NuxtLinkLocale>

        <NuxtLinkLocale to="/articles" class="block min-h-11 py-2.5" @click="open=false">{{ t('nav.articles') }}</NuxtLinkLocale>

        <NuxtLinkLocale to="/about" class="block min-h-11 py-2.5" @click="open=false">{{ t('nav.about') }}</NuxtLinkLocale>

        <NuxtLinkLocale to="/support" class="block min-h-11 py-2.5" @click="open=false">{{ t('nav.support') }}</NuxtLinkLocale>

        <NuxtLinkLocale to="/track-order" class="block min-h-11 py-2.5" @click="open=false">{{ t('nav.track') }}</NuxtLinkLocale>

        <NuxtLinkLocale to="/cart" class="block min-h-11 py-2.5" data-testid="nav-cart-mobile" @click="open=false">

          {{ t('nav.cart') }}<template v-if="cartCountLabel !== null"> ({{ cartCountLabel }})</template>

        </NuxtLinkLocale>

        <div v-if="!isLoggedIn" class="mt-3"><AuthNavActions variant="drawer" /></div>

      </div>
      </Transition>

    </header>

    <main
      id="main"
      class="min-w-0 flex-1"
    >

      <slot />

    </main>

    <SiteFooter v-if="showFooter" />

    <SupportWidget />

    <AppToast />

  </div>

</template>

<style scoped>
.header-cart,
.header-menu-toggle {
  position: relative;
  width: 2.65rem;
  height: 2.65rem;
  flex: none;
  display: grid;
  place-items: center;
  border: 1px solid var(--line);
  border-radius: 50%;
  background: color-mix(in srgb, var(--surface) 88%, transparent);
  color: var(--text);
  transition: border-color 180ms ease, background 180ms ease, transform 180ms ease;
}
.header-cart:hover,
.header-menu-toggle:hover,
.header-menu-toggle[aria-expanded="true"] {
  border-color: color-mix(in srgb, var(--gold) 55%, var(--line));
  background: var(--surface);
}
.header-cart:active,
.header-menu-toggle:active { transform: scale(.96); }
.header-cart svg,
.header-menu-toggle svg { width: 1.15rem; }
.header-cart__badge {
  position: absolute;
  top: -.2rem;
  inset-inline-end: -.25rem;
  min-width: 1.15rem;
  height: 1.15rem;
  padding: 0 .2rem;
  display: grid;
  place-items: center;
  border: 2px solid var(--bg);
  border-radius: 999px;
  background: var(--accent);
  color: white;
  font-size: .55rem;
  font-weight: 800;
}
@media (max-width: 420px) {
  .header-cart,
  .header-menu-toggle { width: 2.4rem; height: 2.4rem; }
  .header-cart svg,
  .header-menu-toggle svg { width: 1.05rem; }
}
@media (min-width: 1024px) {
  .header-menu-toggle { display: none !important; }
}
.mobile-menu-panel { transform-origin: top; overflow: hidden; }
.mobile-menu-enter-active,
.mobile-menu-leave-active { transition: opacity 220ms ease, transform 220ms ease, max-height 260ms ease; }
.mobile-menu-enter-from,
.mobile-menu-leave-to { opacity: 0; transform: translateY(-10px) scaleY(.98); max-height: 0; }
.mobile-menu-enter-to,
.mobile-menu-leave-from { opacity: 1; transform: translateY(0) scaleY(1); max-height: 42rem; }
@media (prefers-reduced-motion: reduce) {
  .mobile-menu-enter-active,
  .mobile-menu-leave-active { transition-duration: 1ms; }
}
</style>

