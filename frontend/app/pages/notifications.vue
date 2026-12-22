<script setup lang="ts">
import { localizeNotification, notificationHref, notificationKind } from "~/utils/notificationUi"
const { t, locale } = useI18n()
const { user, loadMe } = useAuth()
const { request } = useApi()
const { formatDateTime } = useFormatDate()
const localePath = useLocalePath()
const items = ref<any[]>([])
const loading = ref(true)
const marking = ref(false)
const filter = ref<"all" | "unread">("all")
const copy: Record<string, any> = {
  fa: { eyebrow: "حساب کاربری", title: "اعلان‌ها", subtitle: "تغییرات مهم سفارش‌ها، پرداخت‌ها و گفتگوهای پشتیبانی شما.", all: "همه", unread: "خوانده‌نشده", mark: "همه خوانده شود", empty: "اعلانی برای نمایش نیست", emptyHint: "به‌روزرسانی‌های مهم حساب شما اینجا نمایش داده می‌شوند.", action: "مشاهده جزئیات", read: "خوانده شد" },
  en: { eyebrow: "Your account", title: "Notifications", subtitle: "Important updates about your orders, payments and support conversations.", all: "All", unread: "Unread", mark: "Mark all as read", empty: "No notifications to show", emptyHint: "Important account updates will appear here.", action: "View details", read: "Read" },
  ar: { eyebrow: "حسابك", title: "الإشعارات", subtitle: "تحديثات مهمة حول الطلبات والمدفوعات ومحادثات الدعم.", all: "الكل", unread: "غير مقروء", mark: "تحديد الكل كمقروء", empty: "لا توجد إشعارات", emptyHint: "ستظهر تحديثات حسابك المهمة هنا.", action: "عرض التفاصيل", read: "مقروء" },
  tr: { eyebrow: "Hesabınız", title: "Bildirimler", subtitle: "Sipariş, ödeme ve destek görüşmelerinizle ilgili önemli güncellemeler.", all: "Tümü", unread: "Okunmamış", mark: "Tümünü okundu işaretle", empty: "Gösterilecek bildirim yok", emptyHint: "Önemli hesap güncellemeleri burada görünür.", action: "Ayrıntıları gör", read: "Okundu" },
}
const c = computed(() => copy[locale.value] || copy.en)
const unread = computed(() => items.value.filter(item => !item.is_read).length)
const visible = computed(() => filter.value === "unread" ? items.value.filter(item => !item.is_read) : items.value)

onMounted(async () => {
  await loadMe()
  if (!user.value) { await navigateTo(localePath({ path: "/login", query: { redirect: "/notifications" } })); return }
  await load()
})
async function load() {
  loading.value = true
  try { const data = await request<any>("/api/v1/notifications"); items.value = (data.items || []).map((item:any) => ({ ...item, ...localizeNotification(item,t) })) }
  finally { loading.value = false }
}
async function openItem(item:any) {
  if (!item.is_read) { await request(`/api/v1/notifications/${item.id}/read`, { method:"POST" }); item.is_read=true }
  const href=notificationHref(item); if(href) await navigateTo(localePath(href))
}
async function markAll() { marking.value=true; try { await request("/api/v1/notifications/read-all",{method:"POST"}); items.value.forEach(item=>item.is_read=true) } finally { marking.value=false } }
</script>

<template>
  <section class="notifications-page"><div class="container-page notifications-shell">
    <header class="notifications-hero"><div><p class="section-kicker">{{ c.eyebrow }}</p><h1>{{ c.title }}</h1><p>{{ c.subtitle }}</p></div><button v-if="unread" class="mark-all" :disabled="marking" @click="markAll"><svg viewBox="0 0 20 20" fill="none"><path d="m3.5 10 3 3L12 7.5M8.5 13l2 2L17 8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>{{ c.mark }}</button></header>
    <nav class="notification-tabs"><button :class="{active:filter==='all'}" @click="filter='all'">{{ c.all }}<span>{{ items.length }}</span></button><button :class="{active:filter==='unread'}" @click="filter='unread'">{{ c.unread }}<span>{{ unread }}</span></button></nav>
    <div v-if="loading" class="notification-skeleton"><i v-for="n in 4" :key="n" /></div>
    <section v-else-if="visible.length" class="notification-feed">
      <button v-for="item in visible" :key="item.id" :class="{unread:!item.is_read}" @click="openItem(item)">
        <span class="feed-icon" :class="`is-${notificationKind(item.type)}`"><svg v-if="notificationKind(item.type)==='ticket'" viewBox="0 0 20 20" fill="none"><path d="M4 4.5h12v8H9l-3.5 3v-3H4v-8Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg><svg v-else-if="notificationKind(item.type)==='payment'" viewBox="0 0 20 20" fill="none"><rect x="3" y="5" width="14" height="10" rx="2" stroke="currentColor" stroke-width="1.5"/><path d="M3 8h14" stroke="currentColor" stroke-width="1.5"/></svg><svg v-else viewBox="0 0 20 20" fill="none"><path d="m3.5 6.5 6.5-3 6.5 3v7l-6.5 3-6.5-3v-7Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg></span>
        <span class="feed-copy"><span class="feed-heading"><strong>{{ item.title }}</strong><i v-if="!item.is_read" /></span><span>{{ item.body }}</span><small>{{ formatDateTime(item.created_at) }}</small></span>
        <span v-if="notificationHref(item)" class="feed-action">{{ c.action }}<svg viewBox="0 0 16 16" fill="none"><path d="m10 3-5 5 5 5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></span><span v-else class="feed-read">{{ c.read }}</span>
      </button>
    </section>
    <section v-else class="notifications-empty"><span><svg viewBox="0 0 24 24" fill="none"><path d="M6 10a6 6 0 0 1 12 0c0 5 2 6 2 6H4s2-1 2-6Zm4 9h4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></span><h2>{{ c.empty }}</h2><p>{{ c.emptyHint }}</p></section>
  </div></section>
</template>

<style scoped>
.notifications-page{min-height:70vh;padding:clamp(2.5rem,6vw,5rem) 0 6rem;background:linear-gradient(180deg,color-mix(in srgb,var(--bg-soft) 60%,transparent),var(--bg) 28rem)}.notifications-shell{max-width:64rem}.notifications-hero{display:flex;align-items:end;justify-content:space-between;gap:1.5rem}.notifications-hero h1{margin:.3rem 0;font-size:clamp(2rem,4vw,3.15rem)}.notifications-hero>div>p:last-child{max-width:38rem;color:var(--muted);font-size:.82rem}.mark-all{display:flex;align-items:center;gap:.45rem;padding:.6rem .8rem;border:1px solid var(--line);border-radius:.8rem;background:var(--surface);color:var(--accent);font-size:.68rem;font-weight:800;transition:.18s}.mark-all:hover{border-color:var(--accent);transform:translateY(-1px)}.mark-all svg{width:1rem}.notification-tabs{width:max-content;display:flex;gap:.3rem;margin:2rem 0 1rem;padding:.3rem;border:1px solid var(--line);border-radius:99px;background:var(--surface)}.notification-tabs button{display:flex;align-items:center;gap:.45rem;padding:.55rem .8rem;border-radius:99px;color:var(--muted);font-size:.7rem;font-weight:750}.notification-tabs span{min-width:1.2rem;padding:.05rem .3rem;border-radius:99px;background:var(--bg-soft);font-size:.58rem}.notification-tabs button.active{background:var(--text);color:var(--surface)}.notification-feed{display:grid;overflow:hidden;border:1px solid var(--line);border-radius:1.25rem;background:var(--surface)}.notification-feed>button{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:1rem;padding:1rem 1.15rem;border-bottom:1px solid var(--line);text-align:start;transition:.18s}.notification-feed>button:last-child{border:0}.notification-feed>button:hover{background:var(--bg-soft)}.notification-feed>button.unread{background:color-mix(in srgb,var(--gold) 7%,var(--surface))}.feed-icon{width:2.7rem;height:2.7rem;display:grid;place-items:center;border-radius:.85rem;background:var(--bg-soft);color:var(--gold)}.feed-icon.is-ticket{color:var(--accent)}.feed-icon.is-payment{color:#277357}.feed-icon svg{width:1.25rem}.feed-copy{display:flex;min-width:0;flex-direction:column}.feed-heading{display:flex;align-items:center;gap:.45rem}.feed-heading strong{font-size:.78rem;font-weight:850}.feed-heading i{width:.42rem;height:.42rem;border-radius:50%;background:var(--accent)}.feed-copy>span:nth-child(2){margin-top:.12rem;color:var(--muted);font-size:.7rem}.feed-copy small{margin-top:.35rem;color:color-mix(in srgb,var(--muted) 80%,transparent);font-size:.58rem}.feed-action{display:flex;align-items:center;gap:.35rem;color:var(--accent);font-size:.65rem;font-weight:800}.feed-action svg{width:.7rem}.feed-read{color:var(--muted);font-size:.6rem}.notifications-empty{display:grid;place-items:center;padding:5rem 1rem;text-align:center}.notifications-empty>span{width:4rem;height:4rem;display:grid;place-items:center;border-radius:1.2rem;background:var(--bg-soft);color:var(--gold)}.notifications-empty svg{width:2rem}.notifications-empty h2{margin-top:1rem;font-size:1.1rem}.notifications-empty p{margin-top:.3rem;color:var(--muted);font-size:.72rem}.notification-skeleton{display:grid;gap:.6rem}.notification-skeleton i{height:5.5rem;border-radius:1rem;background:linear-gradient(90deg,var(--bg-soft),var(--surface),var(--bg-soft));background-size:200%;animation:shimmer 1.3s infinite}@keyframes shimmer{to{background-position:-200% 0}}@media(max-width:650px){.notifications-hero{align-items:start;flex-direction:column}.mark-all{align-self:stretch;justify-content:center}.notification-feed>button{grid-template-columns:auto 1fr}.feed-action,.feed-read{grid-column:2}.feed-icon{width:2.35rem;height:2.35rem}.notifications-page{padding-top:2rem}}
.notifications-page{min-height:0;padding-bottom:3rem}@media(max-width:650px){.notifications-page{padding-bottom:2rem}}
</style>
