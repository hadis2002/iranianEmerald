<script setup lang="ts">
const { t, locale, locales } = useI18n()
const colorMode = useColorMode()
const open = ref(false)
const localeList = computed(() => locales.value as { code: string; name: string }[])
const languageLabel = computed(() => ({ fa: "زبان", en: "Language", ar: "اللغة", tr: "Dil" }[locale.value] || "Language"))
const themeLabel = computed(() => ({ fa: "ظاهر", en: "Appearance", ar: "المظهر", tr: "Görünüm" }[locale.value] || "Appearance"))

function changeLocale(code: string) {
  const cookie = useCookie<string>("damghan-lang")
  cookie.value = code
  const next = useSwitchLocalePath()(code) || (code === "fa" ? "/" : `/${code}`)
  if (import.meta.client) window.location.assign(next)
}

function changeTheme(value: "light" | "dark" | "system") {
  colorMode.preference = value
  if (value !== "system") colorMode.value = value
}
</script>

<template>
  <div class="preferences-menu">
    <button type="button" class="utility-button" :aria-expanded="open" :aria-label="themeLabel" @click="open = !open">
      <svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M10 2.75v1.5M10 15.75v1.5M2.75 10h1.5M15.75 10h1.5M4.87 4.87l1.06 1.06M14.07 14.07l1.06 1.06M15.13 4.87l-1.06 1.06M5.93 14.07l-1.06 1.06" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/><circle cx="10" cy="10" r="3.25" stroke="currentColor" stroke-width="1.4"/></svg>
    </button>
    <button v-if="open" class="preferences-menu__scrim" type="button" aria-label="Close" @click="open = false" />
    <div v-if="open" class="preferences-popover">
      <section><p>{{ themeLabel }}</p><div class="theme-grid"><button v-for="item in (['light','dark','system'] as const)" :key="item" :class="{ 'is-active': colorMode.preference === item }" @click="changeTheme(item)">{{ t(`theme.${item}`) }}</button></div></section>
      <section><p>{{ languageLabel }}</p><div class="language-list"><button v-for="item in localeList" :key="item.code" :class="{ 'is-active': locale === item.code }" @click="changeLocale(item.code)"><span>{{ item.name }}</span><span v-if="locale === item.code">✓</span></button></div></section>
    </div>
  </div>
</template>

<style scoped>
.preferences-menu{position:relative}.utility-button{width:2.65rem;height:2.65rem;display:grid;place-items:center;border:1px solid var(--line);border-radius:50%;background:color-mix(in srgb,var(--surface) 88%,transparent);color:var(--muted);transition:.18s}.utility-button:hover,.utility-button[aria-expanded=true]{color:var(--text);border-color:color-mix(in srgb,var(--gold) 55%,var(--line));background:var(--surface)}.utility-button svg{width:1.1rem}.preferences-menu__scrim{position:fixed;inset:0;z-index:48}.preferences-popover{position:absolute;z-index:49;top:calc(100% + .7rem);inset-inline-end:0;width:min(18rem,calc(100vw - 2rem));padding:1rem;border:1px solid var(--line);border-radius:1.2rem;background:var(--surface);box-shadow:0 22px 60px -22px rgba(44,36,30,.42);animation:pref-in .16s ease-out}.preferences-popover section+section{margin-top:1rem;padding-top:1rem;border-top:1px solid var(--line)}.preferences-popover p{margin-bottom:.6rem;color:var(--muted);font-size:.7rem;font-weight:700}.theme-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:.35rem}.theme-grid button{padding:.55rem .25rem;border:1px solid var(--line);border-radius:.7rem;font-size:.7rem}.theme-grid button.is-active{border-color:var(--accent);background:color-mix(in srgb,var(--accent) 8%,var(--surface));color:var(--accent);font-weight:700}.language-list{display:grid;grid-template-columns:1fr 1fr;gap:.25rem}.language-list button{display:flex;justify-content:space-between;padding:.5rem .55rem;border-radius:.6rem;font-size:.72rem;text-align:start}.language-list button:hover{background:var(--bg-soft)}.language-list button.is-active{color:var(--accent);font-weight:800}@keyframes pref-in{from{opacity:0;transform:translateY(-5px) scale(.98)}}@media(max-width:767px){.utility-button{display:none}}
</style>
