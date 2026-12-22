<script setup lang="ts">
withDefaults(defineProps<{ variant?: "bar" | "drawer" }>(), { variant: "bar" })

const { t } = useI18n()
const { user, authStatus, logout } = useAuth()
const isLoggedIn = computed(() => authStatus.value === "user" && !!user.value)
const fullName = computed(() => [user.value?.first_name, user.value?.last_name].filter(Boolean).join(" ") || user.value?.email || t("nav.account"))
const initial = computed(() => String(user.value?.first_name || user.value?.email || "U").trim().charAt(0).toUpperCase())
const mounted = ref(false)
onMounted(() => { mounted.value = true })
const menuOpen = ref(false)

function closeMenu() { menuOpen.value = false }

function onKeydown(event: KeyboardEvent) {
  if (event.key === "Escape") closeMenu()
}

onMounted(() => window.addEventListener("keydown", onKeydown))
onUnmounted(() => window.removeEventListener("keydown", onKeydown))
</script>

<template>
  <div v-if="!mounted || authStatus === 'booting'" class="account-trigger account-trigger--loading" aria-hidden="true" />

  <div v-else-if="!isLoggedIn" :class="variant === 'drawer' ? 'guest-actions guest-actions--drawer' : 'guest-actions'">
    <NuxtLinkLocale to="/login" class="header-login" data-testid="nav-login" :aria-label="t('nav.login')">
      <svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M10 10.5a3.25 3.25 0 1 0 0-6.5 3.25 3.25 0 0 0 0 6.5ZM4.5 16.25c.65-2.65 2.85-4 5.5-4s4.85 1.35 5.5 4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" /></svg>
      <span>{{ t("nav.login") }}</span>
    </NuxtLinkLocale>
    <NuxtLinkLocale v-if="variant === 'drawer'" to="/register" class="header-register">{{ t("nav.register") }}</NuxtLinkLocale>
  </div>

  <div v-else-if="variant === 'drawer'" class="drawer-account" data-testid="auth-nav-user">
    <div class="drawer-account__identity"><span class="account-avatar">{{ initial }}</span><div><strong>{{ fullName }}</strong><small>{{ user?.email }}</small></div></div>
    <NuxtLinkLocale v-if="user?.role === 'admin'" to="/admin" class="drawer-account__admin">{{ t("admin.dashboard") }}</NuxtLinkLocale>
    <div class="drawer-account__links">
      <NuxtLinkLocale to="/account">{{ t("nav.account") }}</NuxtLinkLocale>
      <NuxtLinkLocale to="/orders">{{ t("nav.myOrders") }}</NuxtLinkLocale>
      <NuxtLinkLocale to="/tickets">{{ t("nav.tickets") }}</NuxtLinkLocale>
      <NuxtLinkLocale to="/notifications">{{ t("nav.notifications") }}</NuxtLinkLocale>
    </div>
    <button type="button" class="drawer-account__logout" @click="logout">{{ t("nav.logout") }}</button>
  </div>

  <div v-else class="account-menu" data-testid="auth-nav-user">
    <button class="account-trigger" type="button" :aria-expanded="menuOpen" aria-haspopup="menu" @click="menuOpen = !menuOpen">
      <span class="account-avatar">{{ initial }}</span>
      <span class="account-trigger__label">{{ fullName }}</span>
      <svg class="account-trigger__chevron" viewBox="0 0 16 16" fill="none" aria-hidden="true"><path d="m4 6 4 4 4-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" /></svg>
    </button>
    <button v-if="menuOpen" class="account-menu__scrim" type="button" aria-label="Close" @click="closeMenu" />
    <div v-if="menuOpen" class="account-popover" role="menu">
      <div class="account-popover__identity"><span class="account-avatar account-avatar--large">{{ initial }}</span><div><strong>{{ fullName }}</strong><small>{{ user?.email }}</small></div></div>
      <NuxtLinkLocale v-if="user?.role === 'admin'" to="/admin" class="account-popover__admin" role="menuitem" @click="closeMenu">
        <svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M3.75 8.25 10 3l6.25 5.25v7a1.5 1.5 0 0 1-1.5 1.5h-9.5a1.5 1.5 0 0 1-1.5-1.5v-7ZM7.25 16.75v-5h5.5v5" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" /></svg>
        {{ t("admin.dashboard") }}
      </NuxtLinkLocale>
      <nav class="account-popover__nav">
        <NuxtLinkLocale to="/account" role="menuitem" @click="closeMenu"><span class="menu-icon"><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><circle cx="10" cy="6.5" r="3" stroke="currentColor" stroke-width="1.5"/><path d="M4.5 16c.6-2.7 2.7-4.1 5.5-4.1s4.9 1.4 5.5 4.1" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></span>{{ t("nav.account") }}</NuxtLinkLocale>
        <NuxtLinkLocale to="/orders" role="menuitem" @click="closeMenu"><span class="menu-icon"><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="m3.5 6.5 6.5-3 6.5 3v7l-6.5 3-6.5-3v-7Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="m3.8 6.6 6.2 3 6.2-3M10 9.6v6.7" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg></span>{{ t("nav.myOrders") }}</NuxtLinkLocale>
        <NuxtLinkLocale to="/tickets" role="menuitem" @click="closeMenu"><span class="menu-icon"><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M4 4.25h12v8.5H9l-3.75 3v-3H4v-8.5Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M7 7.25h6M7 9.75h4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></span>{{ t("nav.tickets") }}</NuxtLinkLocale>
        <NuxtLinkLocale to="/notifications" role="menuitem" @click="closeMenu"><span class="menu-icon"><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M5.25 8.5a4.75 4.75 0 0 1 9.5 0c0 4 1.5 4.5 1.5 4.5H3.75s1.5-.5 1.5-4.5ZM8.25 15.25a1.9 1.9 0 0 0 3.5 0" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></span>{{ t("nav.notifications") }}</NuxtLinkLocale>
      </nav>
      <button type="button" class="account-popover__logout" role="menuitem" @click="closeMenu(); logout()"><svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M8 4H4.5v12H8M12.5 6.5 16 10l-3.5 3.5M7 10h9" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>{{ t("nav.logout") }}</button>
    </div>
  </div>
</template>

<style scoped>
.guest-actions{display:flex;align-items:center}.header-login,.header-register{display:inline-flex;align-items:center;justify-content:center;gap:.45rem;min-height:2.5rem;padding:.45rem .85rem;border-radius:999px;font-size:.78rem;font-weight:700}.header-login{color:var(--text);border:1px solid var(--line);background:color-mix(in srgb,var(--surface) 88%,transparent)}.header-login:hover{border-color:color-mix(in srgb,var(--gold) 55%,var(--line));background:var(--surface)}.header-login svg{width:1.05rem}.header-register{color:var(--accent)}.guest-actions--drawer{display:grid;grid-template-columns:1fr 1fr;gap:.65rem;padding-top:1rem;border-top:1px solid var(--line)}.guest-actions--drawer .header-login{background:var(--accent);color:white;border-color:var(--accent)}.guest-actions--drawer .header-register{border:1px solid var(--line)}.account-menu{position:relative}.account-trigger{height:2.65rem;display:flex;align-items:center;gap:.55rem;padding:.25rem .55rem .25rem .3rem;border:1px solid var(--line);border-radius:999px;background:color-mix(in srgb,var(--surface) 90%,transparent);transition:.18s}.account-trigger:hover,.account-trigger[aria-expanded=true]{border-color:color-mix(in srgb,var(--gold) 55%,var(--line));background:var(--surface);box-shadow:0 8px 26px -18px rgba(44,36,30,.5)}.account-trigger--loading{width:6rem;background:var(--bg-soft);animation:pulse 1.4s infinite}.account-avatar{width:2rem;height:2rem;flex:none;display:grid;place-items:center;border-radius:50%;background:linear-gradient(145deg,var(--accent),color-mix(in srgb,var(--accent) 65%,#1a1410));color:white;font-size:.75rem;font-weight:800}.account-avatar--large{width:2.55rem;height:2.55rem;font-size:.9rem}.account-trigger__label{max-width:7rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:.75rem;font-weight:700}.account-trigger__chevron{width:.8rem;color:var(--muted);transition:.18s}.account-trigger[aria-expanded=true] .account-trigger__chevron{transform:rotate(180deg)}.account-menu__scrim{position:fixed;inset:0;z-index:48;cursor:default}.account-popover{position:absolute;z-index:49;top:calc(100% + .7rem);inset-inline-end:0;width:min(19rem,calc(100vw - 2rem));padding:.65rem;border:1px solid var(--line);border-radius:1.25rem;background:color-mix(in srgb,var(--surface) 96%,var(--bg));box-shadow:0 22px 60px -22px rgba(44,36,30,.42);transform-origin:top;animation:menu-in .16s ease-out}.account-popover__identity{display:flex;align-items:center;gap:.75rem;padding:.65rem .6rem .85rem}.account-popover__identity div,.drawer-account__identity div{display:flex;min-width:0;flex-direction:column}.account-popover__identity strong,.drawer-account__identity strong{font-size:.85rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.account-popover__identity small,.drawer-account__identity small{font-size:.68rem;color:var(--muted);direction:ltr;text-align:start;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.account-popover__admin{display:flex;align-items:center;gap:.55rem;padding:.7rem .75rem;margin-bottom:.45rem;border-radius:.85rem;background:linear-gradient(135deg,var(--accent),color-mix(in srgb,var(--accent) 78%,#1a1410));color:white;font-size:.78rem;font-weight:800}.account-popover__admin svg{width:1rem}.account-popover__nav{display:grid;padding:.35rem 0;border-block:1px solid var(--line)}.account-popover__nav a{display:flex;align-items:center;gap:.65rem;padding:.65rem .7rem;border-radius:.75rem;font-size:.78rem;font-weight:600}.account-popover__nav a:hover{background:var(--bg-soft)}.menu-icon{width:1.35rem;height:1.35rem;display:grid;place-items:center;color:var(--gold);font-size:.8rem}.account-popover__logout{width:100%;padding:.7rem;margin-top:.35rem;border-radius:.75rem;color:var(--muted);font-size:.76rem;font-weight:700;text-align:start}.account-popover__logout:hover{background:color-mix(in srgb,#b42318 7%,transparent);color:#b42318}.drawer-account{display:grid;gap:.7rem;padding:1rem;border:1px solid var(--line);border-radius:1.2rem;background:var(--surface)}.drawer-account__identity{display:flex;align-items:center;gap:.7rem;padding-bottom:.7rem;border-bottom:1px solid var(--line)}.drawer-account__admin{padding:.72rem;border-radius:.8rem;background:var(--accent);color:white;font-size:.8rem;font-weight:800;text-align:center}.drawer-account__links{display:grid}.drawer-account__links a{min-height:2.65rem;display:flex;align-items:center;padding:.5rem .35rem;border-bottom:1px solid color-mix(in srgb,var(--line) 65%,transparent);font-size:.82rem;font-weight:600}.drawer-account__logout{min-height:2.5rem;color:#b42318;font-size:.8rem;font-weight:700;text-align:start}@keyframes menu-in{from{opacity:0;transform:translateY(-5px) scale(.98)}}@keyframes pulse{50%{opacity:.5}}@media(max-width:767px){.account-trigger__label,.account-trigger__chevron{display:none}.account-trigger{width:2.65rem;padding:.25rem;justify-content:center}.account-avatar{width:2rem;height:2rem}.header-login span{display:none}.header-login{width:2.65rem;padding:.25rem}.guest-actions:not(.guest-actions--drawer) .header-register{display:none}}
.menu-icon{font-size:0}.menu-icon svg{width:1.15rem;height:1.15rem}.account-popover__logout{display:flex;align-items:center;gap:.65rem}.account-popover__logout svg{width:1.15rem;flex:none}
</style>
