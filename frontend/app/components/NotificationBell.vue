<script setup lang="ts">
import { localizeNotification, notificationHref, notificationKind } from "~/utils/notificationUi"

const { user } = useAuth()
const { request } = useApi()
const { t, locale } = useI18n()
const { formatDateTime } = useFormatDate()
const localePath = useLocalePath()
const open = ref(false)
const unread = ref(0)
const items = ref<any[]>([])
const root = ref<HTMLElement | null>(null)
const loading = ref(false)
const route = useRoute()
const c = computed(() => ({
  fa: { all: "مشاهده همه", empty: "اعلان تازه‌ای ندارید", new: "جدید" },
  en: { all: "View all", empty: "You’re all caught up", new: "New" },
  ar: { all: "عرض الكل", empty: "لا توجد إشعارات جديدة", new: "جديد" },
  tr: { all: "Tümünü gör", empty: "Yeni bildiriminiz yok", new: "Yeni" },
}[locale.value] || { all: "View all", empty: "You’re all caught up", new: "New" }))

async function load() {
  if (!user.value) return
  loading.value = true
  try {
    const data = await request<any>("/api/v1/notifications")
    unread.value = data.unread || 0
    items.value = (data.items || []).slice(0, 6).map((item: any) => ({ ...item, ...localizeNotification(item, t) }))
  } finally { loading.value = false }
}

onMounted(load)
watch(user, load)
watch(() => route.fullPath, () => { open.value = false })

function onDocClick(event: MouseEvent) { if (!root.value?.contains(event.target as Node)) open.value = false }
function onEsc(event: KeyboardEvent) { if (event.key === "Escape") open.value = false }
watch(open, (value) => {
  if (!import.meta.client) return
  const method = value ? "addEventListener" : "removeEventListener"
  document[method]("click", onDocClick)
  document[method]("keydown", onEsc)
})
onBeforeUnmount(() => { if (import.meta.client) { document.removeEventListener("click", onDocClick); document.removeEventListener("keydown", onEsc) } })

async function openNote(item: any) {
  if (!item.is_read) {
    await request(`/api/v1/notifications/${item.id}/read`, { method: "POST" })
    item.is_read = true; unread.value = Math.max(0, unread.value - 1)
  }
  open.value = false
  const href = notificationHref(item)
  if (href) await navigateTo(localePath(href))
}
async function markAll() {
  await request("/api/v1/notifications/read-all", { method: "POST" })
  items.value.forEach(item => { item.is_read = true }); unread.value = 0
}
</script>

<template>
  <div ref="root" class="notification-menu">
    <button class="notification-trigger" data-testid="notif-bell" :aria-label="t('nav.notifications')+(unread?' '+(unread>9?'9+':unread):'')" :aria-expanded="open" @click.stop="open = !open">
      <svg viewBox="0 0 20 20" fill="none" aria-hidden="true"><path d="M5.25 8.5a4.75 4.75 0 0 1 9.5 0c0 4 1.5 4.5 1.5 4.5H3.75s1.5-.5 1.5-4.5ZM8.25 15.25a1.9 1.9 0 0 0 3.5 0" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>
      <span v-if="unread" class="notification-count" aria-hidden="true">{{ unread > 9 ? '9+' : unread }}</span>
    </button>
    <Transition name="popover">
      <section v-if="open" class="notification-popover">
        <header><div><h2>{{ t('nav.notifications') }}</h2><span v-if="unread">{{ unread }} {{ c.new }}</span></div><button v-if="unread" @click="markAll">{{ t('admin.markAllRead') }}</button></header>
        <div v-if="loading" class="notification-loading"><i v-for="n in 3" :key="n" /></div>
        <div v-else-if="!items.length" class="notification-empty"><svg viewBox="0 0 24 24" fill="none"><path d="M6 10a6 6 0 0 1 12 0c0 5 2 6 2 6H4s2-1 2-6Zm4 9h4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg><p>{{ c.empty }}</p></div>
        <div v-else class="notification-list">
          <button v-for="item in items" :key="item.id" :class="{ unread: !item.is_read }" @click="openNote(item)">
            <span class="notification-icon" :class="`is-${notificationKind(item.type)}`">
              <svg v-if="notificationKind(item.type)==='ticket'" viewBox="0 0 20 20" fill="none"><path d="M4 4.5h12v8H9l-3.5 3v-3H4v-8Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>
              <svg v-else-if="notificationKind(item.type)==='payment'" viewBox="0 0 20 20" fill="none"><rect x="3" y="5" width="14" height="10" rx="2" stroke="currentColor" stroke-width="1.5"/><path d="M3 8h14" stroke="currentColor" stroke-width="1.5"/></svg>
              <svg v-else viewBox="0 0 20 20" fill="none"><path d="m3.5 6.5 6.5-3 6.5 3v7l-6.5 3-6.5-3v-7Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>
            </span>
            <span class="notification-copy"><strong>{{ item.title }}</strong><span>{{ item.body }}</span><small>{{ formatDateTime(item.created_at) }}</small></span><i v-if="!item.is_read" />
          </button>
        </div>
        <NuxtLinkLocale to="/notifications" class="notification-all" @click="open=false">{{ c.all }}<span>←</span></NuxtLinkLocale>
      </section>
    </Transition>
  </div>
</template>

<style scoped>
.notification-menu{position:relative}.notification-trigger{position:relative;width:2.65rem;height:2.65rem;display:grid;place-items:center;border:1px solid var(--line);border-radius:50%;background:var(--surface);color:var(--text);transition:.18s}.notification-trigger:hover,.notification-trigger[aria-expanded=true]{border-color:color-mix(in srgb,var(--gold) 55%,var(--line));transform:translateY(-1px)}.notification-trigger svg{width:1.12rem}.notification-count{position:absolute;top:-.25rem;inset-inline-end:-.25rem;min-width:1.15rem;height:1.15rem;padding:0 .18rem;display:grid;place-items:center;border:2px solid var(--bg);border-radius:99px;background:var(--accent);color:var(--on-accent);font-size:.52rem;font-weight:900}.notification-popover{position:absolute;z-index:60;top:calc(100% + .7rem);inset-inline-end:0;width:min(24rem,calc(100vw - 1.5rem));overflow:hidden;border:1px solid var(--line);border-radius:1.25rem;background:var(--surface);box-shadow:0 24px 70px -28px rgba(35,24,18,.5)}.notification-popover header{display:flex;align-items:center;justify-content:space-between;padding:1rem;border-bottom:1px solid var(--line)}.notification-popover header div{display:flex;align-items:center;gap:.5rem}.notification-popover h2{font-size:.88rem;font-weight:850}.notification-popover header span{padding:.18rem .42rem;border-radius:99px;background:color-mix(in srgb,var(--accent) 10%,transparent);color:var(--accent);font-size:.58rem;font-weight:800}.notification-popover header button{color:var(--accent);font-size:.66rem;font-weight:750}.notification-list{max-height:22rem;overflow:auto}.notification-list>button{width:100%;display:grid;grid-template-columns:auto 1fr auto;align-items:start;gap:.7rem;padding:.85rem 1rem;border-bottom:1px solid color-mix(in srgb,var(--line) 65%,transparent);text-align:start;transition:.16s}.notification-list>button:hover{background:var(--bg-soft)}.notification-list>button.unread{background:color-mix(in srgb,var(--gold) 7%,var(--surface))}.notification-icon{width:2.15rem;height:2.15rem;display:grid;place-items:center;border-radius:.7rem;background:var(--bg-soft);color:var(--gold)}.notification-icon.is-ticket{color:var(--accent)}.notification-icon.is-payment{color:#277357}.notification-icon svg{width:1.1rem}.notification-copy{display:flex;min-width:0;flex-direction:column}.notification-copy strong{font-size:.72rem;font-weight:800}.notification-copy>span{margin-top:.12rem;color:var(--muted);font-size:.66rem;line-height:1.65}.notification-copy small{margin-top:.25rem;color:color-mix(in srgb,var(--muted) 75%,transparent);font-size:.56rem}.notification-list>button>i{width:.42rem;height:.42rem;margin-top:.35rem;border-radius:50%;background:var(--accent)}.notification-all{display:flex;align-items:center;justify-content:center;gap:.4rem;padding:.78rem;color:var(--accent);font-size:.68rem;font-weight:800}.notification-all:hover{background:var(--bg-soft)}.notification-empty{display:grid;place-items:center;gap:.5rem;padding:2rem;color:var(--muted);font-size:.72rem}.notification-empty svg{width:2rem}.notification-loading{display:grid;gap:.5rem;padding:1rem}.notification-loading i{height:3.5rem;border-radius:.8rem;background:linear-gradient(90deg,var(--bg-soft),var(--surface),var(--bg-soft));background-size:200%;animation:shimmer 1.2s infinite}.popover-enter-active,.popover-leave-active{transition:.18s ease}.popover-enter-from,.popover-leave-to{opacity:0;transform:translateY(-7px) scale(.98)}@keyframes shimmer{to{background-position:-200% 0}}
</style>
