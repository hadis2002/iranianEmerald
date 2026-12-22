<script setup lang="ts">
import { packagingPhotoSrc } from "~/utils/productVisuals"

const { t, locale } = useI18n()
const { request } = useApi()
const { user, loadMe } = useAuth()
const { formatDateTime } = useFormatDate()
const { formatMoney } = useFormatMoney()
const route = useRoute()
const tab = ref<"all" | "retail" | "wholesale" | "export">((String(route.query.tab || "all") as any))
const orders = ref<any[]>([])
const wholesale = ref<any[]>([])
const exports = ref<any[]>([])
const invoices = ref<any[]>([])
const quotes = ref<any[]>([])
const loading = ref(true)
const loadFailed = ref(false)
const accepted = reactive<Record<string, number | null>>({})
const deciding = ref("")

const copyByLocale: Record<string, any> = {
  fa: { eyebrow: "حساب کاربری", title: "سفارش‌های من", subtitle: "وضعیت خریدها، درخواست‌ها و پیش‌فاکتورهای خود را یکجا دنبال کنید.", active: "در جریان", completed: "تحویل‌شده", total: "همه سفارش‌ها", latest: "آخرین سفارش", details: "مشاهده جزئیات", next: "اقدام لازم", track: "پیگیری سفارش", emptyTitle: "هنوز سفارشی ندارید", emptyText: "با انتخاب باقلوای دلخواهتان، اولین سفارش را ثبت کنید.", shop: "مشاهده محصول", retry: "تلاش دوباره", items: "قلم", invoice: "پیش‌فاکتور", print: "چاپ", request: "درخواست", order: "سفارش", payment: "پرداخت", ordered: "ثبت‌شده در", noAmount: "در انتظار قیمت‌گذاری" },
  en: { eyebrow: "Your account", title: "My orders", subtitle: "Track purchases, requests and proforma invoices in one place.", active: "In progress", completed: "Delivered", total: "All orders", latest: "Latest order", details: "View details", next: "Action needed", track: "Track order", emptyTitle: "No orders yet", emptyText: "Choose your preferred baklava to place your first order.", shop: "Shop product", retry: "Try again", items: "items", invoice: "Proforma", print: "Print", request: "Request", order: "Order", payment: "Payment", ordered: "Placed", noAmount: "Awaiting quotation" },
  ar: { eyebrow: "حسابك", title: "طلباتي", subtitle: "تابع مشترياتك وطلباتك وفواتيرك الأولية في مكان واحد.", active: "قيد التنفيذ", completed: "تم التسليم", total: "كل الطلبات", latest: "أحدث طلب", details: "عرض التفاصيل", next: "يتطلب إجراء", track: "تتبع الطلب", emptyTitle: "لا توجد طلبات بعد", emptyText: "اختر البقلاوة المفضلة لديك لإنشاء أول طلب.", shop: "تصفح المنتج", retry: "حاول مجدداً", items: "عناصر", invoice: "فاتورة أولية", print: "طباعة", request: "طلب", order: "طلب", payment: "الدفع", ordered: "تاريخ الطلب", noAmount: "بانتظار التسعير" },
  tr: { eyebrow: "Hesabınız", title: "Siparişlerim", subtitle: "Alışverişleri, talepleri ve proforma faturaları tek yerde takip edin.", active: "Devam ediyor", completed: "Teslim edildi", total: "Tüm siparişler", latest: "Son sipariş", details: "Ayrıntıları gör", next: "İşlem gerekli", track: "Siparişi takip et", emptyTitle: "Henüz sipariş yok", emptyText: "İlk siparişiniz için ürününüzü seçin.", shop: "Ürünü incele", retry: "Tekrar dene", items: "ürün", invoice: "Proforma", print: "Yazdır", request: "Talep", order: "Sipariş", payment: "Ödeme", ordered: "Oluşturuldu", noAmount: "Teklif bekleniyor" },
}
const c = computed(() => copyByLocale[locale.value] || copyByLocale.en)

onMounted(async () => { await loadMe(); if (!user.value) { await navigateTo(useLocalePath()({ path: "/login", query: { redirect: "/orders" } })); return }; await load() })

async function load() {
  loading.value = true; loadFailed.value = false
  try {
    const results = await Promise.allSettled([
      request<any[]>("/api/v1/orders"), request<any[]>("/api/v1/wholesale/requests"), request<any[]>("/api/v1/export/requests"),
      request<any[]>("/api/v1/invoices"), request<any[]>("/api/v1/wholesale/quotes"), request<any[]>("/api/v1/export/quotes"),
    ])
    const value = (i: number) => results[i].status === "fulfilled" ? (results[i] as PromiseFulfilledResult<any[]>).value || [] : []
    orders.value = value(0); wholesale.value = value(1); exports.value = value(2); invoices.value = value(3); quotes.value = [...value(4), ...value(5)]
    loadFailed.value = results.some((result) => result.status === "rejected")
  } finally { loading.value = false }
}

function measure(item: any) {
  const basis = item.order_basis || item.order_mode || "weight"
  if (basis === "quantity") return `${t("product.quantityLabel")}: ${item.quantity}`
  if (item.weight_kg) return `${t("orders.weightLabel")}: ${item.weight_kg} ${t("product.kg")}`
  return ""
}

function itemCount(item: any) { return (item.items || []).reduce((sum: number, line: any) => sum + Number(line.quantity || 1), 0) }
function imageFor(item: any) { return packagingPhotoSrc(item.items?.[0]?.snapshot?.packaging_code || item.packaging_code || "gift") }
function isActiveStatus(status: string) { return !["delivered", "cancelled", "rejected", "failed"].includes(status) }
function needsAction(row: any) { return row.status === "awaiting_customer" }

const allRows = computed(() => {
  const retail = orders.value.map((item) => ({ type: item.channel, id: item.id, number: item.order_number, date: item.created_at, status: item.status, amount: item.total, currency: item.currency, payment: item.payments?.[0]?.status, measure: itemCount(item) ? `${itemCount(item)} ${c.value.items}` : "", image: imageFor(item), quote: null, href: `/orders/${item.id}` }))
  const requests = (items: any[], type: "wholesale" | "export") => items.map((item) => { const quote = quotes.value.find((q) => q.request_id === item.id); return { type: item.kind || type, id: item.id, number: item.request_number, date: item.created_at, status: item.status, amount: quote?.current?.total, currency: item.currency || quote?.current?.currency, payment: null, measure: measure(item), image: packagingPhotoSrc(item.packaging_code || "gift"), quote, href: type === "export" ? "/export/quotes" : `/orders?tab=wholesale&request=${item.id}`, decidePath: type } })
  const all = [...retail, ...requests(wholesale.value, "wholesale"), ...requests(exports.value, "export")].sort((a, b) => String(b.date).localeCompare(String(a.date)))
  return all
})
const rows = computed(() => tab.value === "all" ? allRows.value : allRows.value.filter(row => row.type === tab.value))
const stats = computed(() => ({ total: orders.value.length + wholesale.value.length + exports.value.length, active: [...orders.value, ...wholesale.value, ...exports.value].filter((o) => isActiveStatus(o.status)).length, completed: orders.value.filter((o) => o.status === "delivered").length }))

const { show } = useToast()
async function decide(quoteId: string, accept: boolean, path = "wholesale") {
  if (deciding.value) return
  deciding.value = quoteId
  try {
    if (accept && accepted[quoteId] == null) { show(t("commerce.agreed"),"err"); return }
    const current = quotes.value.find(q => q.id === quoteId)
    await request(`/api/v1/${path}/quotes/${quoteId}/${accept ? "accept" : "decline"}`, {
      method: "POST", query: {version: String(current.current_version), ...(accept ? {terms_version:String(accepted[quoteId])} : {})}
    })
    await load()
  } catch { show(t("trade.failed"),"err") }
  finally { deciding.value = "" }
}
</script>

<template>
  <section class="orders-page">
    <div class="container-page orders-shell">
      <header class="orders-hero">
        <div><p class="section-kicker">{{ c.eyebrow }}</p><h1>{{ c.title }}</h1><p>{{ c.subtitle }}</p></div>
        <NuxtLinkLocale to="/product" class="btn btn-primary orders-hero__cta"><span>＋</span>{{ c.shop }}</NuxtLinkLocale>
      </header>

      <section v-if="!loading && stats.total" class="orders-stats" aria-label="Order overview">
        <div><span class="orders-stats__icon is-total">⌘</span><p><strong>{{ stats.total }}</strong><small>{{ c.total }}</small></p></div>
        <div><span class="orders-stats__icon is-active">↻</span><p><strong>{{ stats.active }}</strong><small>{{ c.active }}</small></p></div>
        <div><span class="orders-stats__icon is-done">✓</span><p><strong>{{ stats.completed }}</strong><small>{{ c.completed }}</small></p></div>
      </section>

      <nav class="orders-tabs" aria-label="Order filters">
        <button v-for="key in (['all','retail','wholesale','export'] as const)" :key="key" :class="{ 'is-active': tab === key }" @click="tab = key">
          {{ t(`orders.filter.${key}`) }}<span>{{ key === 'all' ? stats.total : allRows.filter(row => row.type === key).length }}</span>
        </button>
      </nav>

      <section v-if="loading" class="orders-loading" aria-live="polite"><article v-for="n in 3" :key="n" class="order-card card"><span class="orders-loading__image" /><div><span /><span /></div></article></section>
      <section v-else-if="loadFailed" class="orders-empty card"><div class="orders-empty__icon">!</div><h2>{{ t("orders.loadFailed") }}</h2><button class="btn btn-primary" @click="load">{{ c.retry }}</button></section>
      <section v-else-if="!rows.length" class="orders-empty card"><div class="orders-empty__icon">◇</div><h2>{{ c.emptyTitle }}</h2><p>{{ c.emptyText }}</p><NuxtLinkLocale to="/product" class="btn btn-primary">{{ c.shop }}</NuxtLinkLocale></section>

      <section v-else class="orders-list">
        <article v-for="(row, index) in rows" :key="row.type + row.id" class="order-card card" :class="{ 'order-card--action': needsAction(row) }">
          <div v-if="needsAction(row)" class="order-card__attention">{{ c.next }}</div>
          <div class="order-card__visual"><img :src="row.image" alt="" width="128" height="128" /></div>
          <div class="order-card__content">
            <div class="order-card__topline"><span>{{ t(`orders.kind.${row.type}`) }}</span><span v-if="index === 0 && tab === 'all'">{{ c.latest }}</span></div>
            <div class="order-card__title"><h2>{{ row.number }}</h2><span class="status-chip" :class="[`is-${row.status}`, { 'is-active': isActiveStatus(row.status) }]">{{ t(`status.${row.status}`, row.status) }}</span></div>
            <p class="order-card__date">{{ c.ordered }} {{ formatDateTime(row.date) }}</p>
            <div class="order-card__facts"><span v-if="row.measure">{{ row.measure }}</span><span v-if="row.payment">{{ c.payment }}: {{ t(`status.${row.payment}`, row.payment) }}</span></div>
            <div v-if="row.quote && needsAction(row) && ['sent', 'viewed'].includes(row.quote.status)" class="quote-action">
              <div><strong>{{ t("orders.quotedReady") }}</strong><p>{{ row.amount ? formatMoney(row.amount, row.currency) : c.noAmount }}</p></div>
              <NuxtLinkLocale v-for="doc in invoices.filter(i => i.quote_id === row.quote.id && i.status === 'issued')" :key="doc.id" :to="'/invoices/' + doc.id" class="btn btn-ghost">{{ doc.number }}</NuxtLinkLocale>
              <TermsConsent v-model="accepted[row.quote.id]" />
              <div><button class="btn btn-primary" :disabled="deciding === row.quote.id" @click="decide(row.quote.id, true, row.decidePath)">{{ t("orders.finalizeYes") }}</button><button class="btn btn-ghost" :disabled="deciding === row.quote.id" @click="decide(row.quote.id, false, row.decidePath)">{{ t("orders.finalizeNo") }}</button></div>
            </div>
          </div>
          <div class="order-card__aside"><strong v-if="row.amount">{{ formatMoney(row.amount, row.currency) }}</strong><span v-else>{{ c.noAmount }}</span><NuxtLinkLocale v-if="row.decidePath && row.type !== 'retail'" :to="`/negotiations/${row.decidePath}/${row.id}`" class="order-card__link">{{ t('neg.room') }}</NuxtLinkLocale><NuxtLinkLocale :to="row.href" class="order-card__link">{{ row.type === 'retail' ? c.details : c.track }}<span aria-hidden="true">←</span></NuxtLinkLocale></div>
        </article>
      </section>

      <section v-if="!loading && invoices.length" class="invoice-section">
        <div class="invoice-section__head"><div><p class="section-kicker">{{ c.invoice }}</p><h2>{{ t("orders.invoices") }}</h2></div></div>
        <div class="invoice-grid"><article v-for="inv in invoices" :key="inv.id" class="invoice-card card"><div><span class="invoice-card__mark">N</span><div><p>{{ inv.number }}</p><small>{{ formatDateTime(inv.created_at) }}</small></div></div><strong>{{ formatMoney(inv.total, inv.currency) }}</strong><NuxtLinkLocale :to="'/invoices/' + inv.id">{{ c.print }} · {{ inv.status === "final" ? t("trade.invoice") : c.invoice }}</NuxtLinkLocale></article></div>
      </section>
    </div>
  </section>
</template>

<style scoped>
.orders-page{min-height:70vh;background:linear-gradient(180deg,color-mix(in srgb,var(--bg-soft) 65%,transparent),var(--bg) 28rem);padding:clamp(2.5rem,6vw,5rem) 0 6rem}.orders-shell{max-width:76rem}.orders-hero{display:flex;justify-content:space-between;align-items:end;gap:2rem}.orders-hero h1{font-size:clamp(2.5rem,5vw,4rem);margin:.35rem 0 .5rem}.orders-hero p:not(.section-kicker){color:var(--muted);max-width:38rem}.orders-hero__cta{flex:none}.orders-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;margin:2.5rem 0 2rem}.orders-stats>div{display:flex;align-items:center;gap:1rem;padding:1.1rem 1.25rem;border:1px solid var(--line);border-radius:1.25rem;background:color-mix(in srgb,var(--surface) 88%,transparent)}.orders-stats__icon{width:2.65rem;height:2.65rem;border-radius:.9rem;display:grid;place-items:center;font-weight:800}.orders-stats__icon.is-total{background:color-mix(in srgb,var(--gold) 16%,transparent);color:#97743f}.orders-stats__icon.is-active{background:color-mix(in srgb,var(--accent) 12%,transparent);color:var(--accent)}.orders-stats__icon.is-done{background:color-mix(in srgb,var(--accent-2) 15%,transparent);color:var(--accent-2)}.orders-stats p{display:flex;flex-direction:column}.orders-stats strong{font-size:1.3rem}.orders-stats small{color:var(--muted);font-size:.75rem}.orders-tabs{display:flex;gap:.4rem;margin-bottom:1.25rem;padding:.35rem;width:max-content;max-width:100%;overflow-x:auto;border-radius:99px;background:color-mix(in srgb,var(--surface) 80%,transparent);border:1px solid var(--line)}.orders-tabs button{display:flex;align-items:center;gap:.5rem;padding:.65rem 1rem;border-radius:99px;color:var(--muted);font-size:.82rem;font-weight:700;white-space:nowrap}.orders-tabs button span{min-width:1.25rem;height:1.25rem;padding:0 .3rem;border-radius:99px;display:grid;place-items:center;background:var(--bg-soft);font-size:.65rem}.orders-tabs button.is-active{background:var(--text);color:var(--surface);box-shadow:0 8px 22px -12px rgba(44,36,30,.7)}.orders-tabs button.is-active span{background:rgba(255,255,255,.16)}.orders-list,.orders-loading{display:grid;gap:.85rem}.order-card{position:relative;display:grid;grid-template-columns:7rem minmax(0,1fr) auto;gap:1.35rem;align-items:center;padding:1.25rem;box-shadow:0 18px 50px -42px rgba(74,52,40,.5);transition:transform .2s,border-color .2s,box-shadow .2s;overflow:hidden}.order-card:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--gold) 40%,var(--line));box-shadow:0 24px 55px -38px rgba(74,52,40,.55)}.order-card--action{border-color:color-mix(in srgb,var(--gold) 55%,var(--line));background:linear-gradient(110deg,color-mix(in srgb,var(--gold) 7%,var(--surface)),var(--surface))}.order-card__attention{position:absolute;top:0;inset-inline-end:0;padding:.28rem .75rem;border-radius:0 0 0 .65rem;background:var(--gold);color:var(--on-gold);font-size:.67rem;font-weight:800}.order-card__visual{width:7rem;aspect-ratio:1;border-radius:1.15rem;overflow:hidden;background:var(--bg-soft);border:1px solid var(--line)}.order-card__visual img{width:100%;height:100%;object-fit:cover}.order-card__topline{display:flex;gap:.75rem;color:var(--gold);font-size:.67rem;font-weight:800;text-transform:uppercase;letter-spacing:.08em}.order-card__topline span+span::before{content:"•";margin-inline-end:.75rem}.order-card__title{display:flex;align-items:center;gap:.75rem;margin:.25rem 0}.order-card__title h2{font-size:1.18rem;direction:ltr;text-align:start}.status-chip{display:inline-flex;align-items:center;padding:.25rem .6rem;border-radius:99px;background:var(--bg-soft);color:var(--muted);font-size:.67rem;font-weight:800;white-space:nowrap}.status-chip.is-active{color:var(--accent);background:color-mix(in srgb,var(--accent) 10%,var(--surface))}.status-chip.is-delivered{color:#28734c;background:#e9f6ef}.status-chip.is-cancelled,.status-chip.is-rejected{color:#b42318;background:#fff1ef}.order-card__date{color:var(--muted);font-size:.78rem}.order-card__facts{display:flex;flex-wrap:wrap;gap:.5rem 1rem;margin-top:.6rem;font-size:.78rem}.order-card__facts span+span::before{content:"·";margin-inline-end:1rem;color:var(--gold)}.order-card__aside{align-self:stretch;min-width:10rem;padding-inline-start:1.5rem;border-inline-start:1px solid var(--line);display:flex;flex-direction:column;justify-content:center;align-items:flex-end;gap:.7rem;text-align:end}.order-card__aside>strong{font-size:1rem}.order-card__aside>span{font-size:.73rem;color:var(--muted)}.order-card__link{display:flex;align-items:center;gap:.45rem;color:var(--accent);font-size:.78rem;font-weight:800}.order-card__link span{transition:.2s}.order-card__link:hover span{transform:translateX(-3px)}.quote-action{display:flex;justify-content:space-between;gap:1rem;align-items:center;margin-top:1rem;padding:1rem;border-radius:1rem;background:color-mix(in srgb,var(--gold) 10%,var(--bg-soft))}.quote-action strong{font-size:.8rem}.quote-action p{font-size:.78rem;color:var(--accent);font-weight:800;margin-top:.15rem}.quote-action>div:last-child{display:flex;gap:.4rem}.quote-action .btn{padding:.55rem .85rem;font-size:.7rem}.orders-empty{display:flex;flex-direction:column;align-items:center;text-align:center;padding:clamp(3rem,8vw,6rem) 1.5rem}.orders-empty__icon{width:4rem;height:4rem;border-radius:1.35rem;display:grid;place-items:center;background:var(--bg-soft);color:var(--gold);font-size:1.6rem;margin-bottom:1.2rem}.orders-empty h2{font-size:1.45rem}.orders-empty p{color:var(--muted);margin:.5rem 0 1.5rem;max-width:28rem}.orders-loading .order-card{min-height:9.5rem}.orders-loading__image,.orders-loading .order-card div span{display:block;border-radius:1rem;background:linear-gradient(90deg,var(--bg-soft),var(--surface),var(--bg-soft));background-size:200%;animation:shimmer 1.4s infinite}.orders-loading__image{width:7rem;height:7rem}.orders-loading .order-card div span{height:1rem;width:15rem;margin:.8rem}.orders-loading .order-card div span+span{width:9rem}@keyframes shimmer{to{background-position:-200% 0}}.invoice-section{margin-top:3.5rem}.invoice-section__head{margin-bottom:1rem}.invoice-section__head h2{font-size:1.65rem}.invoice-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:1rem}.invoice-card{display:grid;grid-template-columns:minmax(0,1fr) auto auto;align-items:center;gap:1rem;padding:1.15rem}.invoice-card>div{display:flex;align-items:center;gap:.75rem;min-width:0}.invoice-card__mark{width:2.5rem;height:2.5rem;border-radius:.75rem;display:grid;place-items:center;background:var(--accent);color:white;font-family:serif;font-weight:800}.invoice-card p{font-weight:700;font-size:.82rem}.invoice-card small{color:var(--muted);font-size:.7rem}.invoice-card>strong{font-size:.85rem}.invoice-card>button{color:var(--accent);font-size:.75rem;font-weight:700}@media(max-width:760px){.orders-hero{align-items:start;flex-direction:column}.orders-stats{grid-template-columns:1fr 1fr 1fr}.orders-stats>div{justify-content:center;padding:.8rem}.orders-stats__icon{display:none}.order-card{grid-template-columns:5rem 1fr}.order-card__visual{width:5rem}.order-card__aside{grid-column:1/-1;flex-direction:row;justify-content:space-between;align-items:center;border-inline-start:0;border-top:1px solid var(--line);padding:1rem 0 0}.invoice-grid{grid-template-columns:1fr}.quote-action{align-items:start;flex-direction:column}}@media(max-width:480px){.orders-page{padding-top:2rem}.orders-hero__cta{width:100%}.orders-stats small{font-size:.67rem}.orders-stats strong{font-size:1.1rem}.order-card{align-items:start;padding:1rem;gap:1rem}.order-card__title{align-items:start;flex-direction:column;gap:.4rem}.order-card__title h2{font-size:1rem}.order-card__topline{padding-inline-end:2.5rem}.order-card__content{min-width:0}.order-card__facts{display:grid}.order-card__facts span+span::before{display:none}}
  .orders-hero h1{font-size:clamp(2rem,4vw,3.15rem)}
  </style>
