<script setup lang="ts">
const { locale } = useI18n()
const { user } = useAuth()
const route = useRoute()
const open = ref(false)
const showWidget = computed(() => !!user.value && route.meta.layout !== "auth")
const copy: Record<string, any> = {
  fa: { title: "چه کاری دارید؟", hint: "سریع‌تر به مقصد برسید", trigger: "دسترسی سریع", close: "بستن", orders: ["سفارش‌های من", "وضعیت خرید و ارسال"], ticket: ["پشتیبانی", "گفتگو یا ثبت تیکت"], wholesale: ["خرید عمده", "دریافت قیمت همکاری"], export: ["درخواست صادرات", "استعلام بین‌المللی"], account: ["حساب کاربری", "مشخصات و امنیت"] },
  en: { title: "What do you need?", hint: "Get there faster", trigger: "Quick access", close: "Close", orders: ["My orders", "Purchases and delivery"], ticket: ["Support", "Chat or open a ticket"], wholesale: ["Wholesale", "Request trade pricing"], export: ["Export request", "International enquiry"], account: ["My account", "Profile and security"] },
  ar: { title: "كيف يمكننا مساعدتك؟", hint: "وصول أسرع", trigger: "وصول سريع", close: "إغلاق", orders: ["طلباتي", "الشراء والتوصيل"], ticket: ["الدعم", "محادثة أو تذكرة"], wholesale: ["الجملة", "طلب سعر تجاري"], export: ["طلب تصدير", "استعلام دولي"], account: ["حسابي", "الملف والأمان"] },
  tr: { title: "Ne yapmak istersiniz?", hint: "Daha hızlı ulaşın", trigger: "Hızlı erişim", close: "Kapat", orders: ["Siparişlerim", "Satın alma ve teslimat"], ticket: ["Destek", "Sohbet veya talep açın"], wholesale: ["Toptan satış", "Ticari fiyat isteyin"], export: ["İhracat talebi", "Uluslararası sorgu"], account: ["Hesabım", "Profil ve güvenlik"] },
}
const c = computed(() => copy[locale.value] || copy.en)
const actions = computed(() => [
  { to: "/orders", key: "orders", icon: "box" },
  { to: "/tickets", key: "ticket", icon: "chat" },
  { to: "/wholesale/request", key: "wholesale", icon: "briefcase" },
  { to: "/export/request", key: "export", icon: "globe" },
  { to: "/account", key: "account", icon: "user" },
])
watch(() => route.fullPath, () => { open.value = false })
</script>

<template>
  <div v-if="showWidget" class="quick-actions" data-testid="quick-actions">
    <Transition name="quick-panel">
      <section v-if="open" class="quick-panel">
        <header><div><h2>{{ c.title }}</h2><p>{{ c.hint }}</p></div><button :aria-label="c.close" @click="open=false"><svg viewBox="0 0 20 20" fill="none"><path d="m5 5 10 10M15 5 5 15" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></button></header>
        <nav :aria-label="c.trigger">
          <NuxtLinkLocale v-for="(item,index) in actions" :key="item.to" :to="item.to" :style="`--delay:${index * 35}ms`" @click="open=false">
            <span class="quick-icon">
              <svg v-if="item.icon==='box'" viewBox="0 0 20 20" fill="none"><path d="m3.5 6.5 6.5-3 6.5 3v7l-6.5 3-6.5-3v-7Zm.3.1 6.2 3 6.2-3M10 9.6v6.7" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>
              <svg v-else-if="item.icon==='chat'" viewBox="0 0 20 20" fill="none"><path d="M4 4.5h12v8H9l-3.5 3v-3H4v-8Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>
              <svg v-else-if="item.icon==='briefcase'" viewBox="0 0 20 20" fill="none"><rect x="3" y="6" width="14" height="10" rx="2" stroke="currentColor" stroke-width="1.5"/><path d="M7 6V4h6v2M3 10h14" stroke="currentColor" stroke-width="1.5"/></svg>
              <svg v-else-if="item.icon==='globe'" viewBox="0 0 20 20" fill="none"><circle cx="10" cy="10" r="7" stroke="currentColor" stroke-width="1.5"/><path d="M3 10h14M10 3c2 2 3 4.3 3 7s-1 5-3 7c-2-2-3-4.3-3-7s1-5 3-7Z" stroke="currentColor" stroke-width="1.5"/></svg>
              <svg v-else viewBox="0 0 20 20" fill="none"><circle cx="10" cy="6.5" r="3" stroke="currentColor" stroke-width="1.5"/><path d="M4.5 16c.6-2.7 2.7-4.1 5.5-4.1s4.9 1.4 5.5 4.1" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>
            </span>
            <span><strong>{{ c[item.key][0] }}</strong><small>{{ c[item.key][1] }}</small></span>
            <svg class="quick-arrow" viewBox="0 0 16 16" fill="none"><path d="m10 3-5 5 5 5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </NuxtLinkLocale>
        </nav>
      </section>
    </Transition>
    <button class="quick-trigger" :aria-expanded="open" :aria-label="open ? c.close : c.trigger" data-testid="quick-actions-toggle" @click="open=!open">
      <svg v-if="!open" viewBox="0 0 24 24" fill="none"><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M18.4 5.6l-2.1 2.1M7.7 16.3l-2.1 2.1" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><circle cx="12" cy="12" r="3.5" stroke="currentColor" stroke-width="1.7"/></svg>
      <svg v-else viewBox="0 0 24 24" fill="none"><path d="m7 7 10 10M17 7 7 17" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>
      <span>{{ open ? c.close : c.trigger }}</span>
    </button>
  </div>
</template>

<style scoped>
.quick-actions{position:fixed;z-index:50;inset-inline-end:1.25rem;bottom:max(1.25rem,env(safe-area-inset-bottom));display:flex;flex-direction:column;align-items:flex-end}.quick-trigger{display:flex;align-items:center;gap:.55rem;min-height:2.9rem;padding:.55rem .9rem;border:1px solid color-mix(in srgb,var(--accent) 75%,white);border-radius:999px;background:linear-gradient(135deg,var(--accent),color-mix(in srgb,var(--accent) 72%,#17100c));color:white;box-shadow:0 14px 35px -17px color-mix(in srgb,var(--accent) 80%,transparent);font-size:.72rem;font-weight:850;transition:.2s}.quick-trigger:hover{transform:translateY(-2px);box-shadow:0 18px 40px -15px color-mix(in srgb,var(--accent) 80%,transparent)}.quick-trigger svg{width:1.12rem}.quick-panel{width:min(21rem,calc(100vw - 1.5rem));margin-bottom:.7rem;padding:.75rem;border:1px solid var(--line);border-radius:1.35rem;background:color-mix(in srgb,var(--surface) 97%,var(--bg));box-shadow:0 25px 70px -28px rgba(35,24,18,.55);transform-origin:bottom right;backdrop-filter:blur(18px)}.quick-panel header{display:flex;align-items:center;justify-content:space-between;padding:.5rem .45rem .8rem}.quick-panel h2{font-size:.9rem;font-weight:850}.quick-panel header p{color:var(--muted);font-size:.63rem}.quick-panel header button{width:2rem;height:2rem;display:grid;place-items:center;border-radius:50%;color:var(--muted)}.quick-panel header button:hover{background:var(--bg-soft);color:var(--text)}.quick-panel header svg{width:1rem}.quick-panel nav{display:grid;gap:.25rem}.quick-panel nav a{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:.7rem;padding:.65rem;border-radius:.9rem;transition:.18s;animation:action-in .28s both;animation-delay:var(--delay)}.quick-panel nav a:hover{background:var(--bg-soft);transform:translateX(-2px)}[dir=ltr] .quick-panel nav a:hover{transform:translateX(2px)}.quick-icon{width:2.2rem;height:2.2rem;display:grid;place-items:center;border-radius:.72rem;background:color-mix(in srgb,var(--gold) 12%,var(--surface));color:var(--gold)}.quick-icon svg{width:1.12rem}.quick-panel nav a>span:nth-child(2){display:flex;flex-direction:column}.quick-panel strong{font-size:.72rem;font-weight:800}.quick-panel small{color:var(--muted);font-size:.6rem}.quick-arrow{width:.8rem;color:var(--muted)}.quick-panel-enter-active,.quick-panel-leave-active{transition:.22s cubic-bezier(.2,.8,.2,1)}.quick-panel-enter-from,.quick-panel-leave-to{opacity:0;transform:translateY(12px) scale(.96)}@keyframes action-in{from{opacity:0;transform:translateY(5px)}}@media(max-width:640px){.quick-actions{inset-inline:0;bottom:0;align-items:stretch;padding:.65rem .75rem max(.65rem,env(safe-area-inset-bottom));pointer-events:none}.quick-panel,.quick-trigger{pointer-events:auto}.quick-panel{width:100%}.quick-trigger{align-self:flex-end}.quick-panel nav{grid-template-columns:1fr 1fr}.quick-panel nav a{grid-template-columns:auto 1fr}.quick-arrow{display:none}.quick-panel small{display:none}}
</style>
