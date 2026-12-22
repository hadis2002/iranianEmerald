<script setup lang="ts">
import { packagingPhotoSrc } from "~/utils/productVisuals"

const route = useRoute()
const localePath = useLocalePath()
const { request } = useApi()
const { authStatus } = useAuth()
const { t, locale } = useI18n()
const { formatDateTime } = useFormatDate()
const { formatMoney } = useFormatMoney()
const { messageFor, isAuthError, logDev } = useOrderFetchError()
const order = ref<any>(null)
const loadError = ref("")
const lastFetchError = ref<any>(null)
const loading = ref(true)
const copied = ref(false)
const steps = ["pending_confirmation", "confirmed", "preparing", "ready_to_ship", "shipped", "delivered"]

const copyByLocale: Record<string, any> = {
  fa: { back: "بازگشت به سفارش‌ها", eyebrow: "جزئیات سفارش", current: "وضعیت فعلی", next: "مرحله بعد", nextHint: "به‌محض تغییر وضعیت، اطلاعات این صفحه به‌روز می‌شود.", items: "اقلام سفارش", summary: "خلاصه پرداخت", subtotal: "مبلغ کالاها", shipping: "هزینه ارسال", discount: "تخفیف", paid: "پرداخت", delivery: "اطلاعات تحویل", recipient: "تحویل‌گیرنده", address: "آدرس ارسال", phone: "شماره تماس", postal: "کد پستی", tracking: "کد رهگیری مرسوله", copy: "کپی", copied: "کپی شد", support: "برای این سفارش کمک می‌خواهید؟", supportHint: "شماره سفارش را هنگام تماس با پشتیبانی اعلام کنید.", contact: "ارتباط با پشتیبانی", package: "بسته", perPackage: "وزن هر بسته", quantity: "تعداد بسته", cancelled: "این سفارش متوقف شده است.", orderDate: "ثبت سفارش" },
  en: { back: "Back to orders", eyebrow: "Order details", current: "Current status", next: "What happens next", nextHint: "This page updates as soon as your order status changes.", items: "Order items", summary: "Payment summary", subtotal: "Items subtotal", shipping: "Shipping", discount: "Discount", paid: "Payment", delivery: "Delivery details", recipient: "Recipient", address: "Shipping address", phone: "Phone", postal: "Postal code", tracking: "Shipment tracking", copy: "Copy", copied: "Copied", support: "Need help with this order?", supportHint: "Share the order number when contacting support.", contact: "Contact support", package: "Package", perPackage: "Weight per package", quantity: "Packages", cancelled: "This order has been stopped.", orderDate: "Ordered" },
  ar: { back: "العودة إلى الطلبات", eyebrow: "تفاصيل الطلب", current: "الحالة الحالية", next: "الخطوة التالية", nextHint: "يتم تحديث هذه الصفحة فور تغير حالة طلبك.", items: "عناصر الطلب", summary: "ملخص الدفع", subtotal: "مجموع المنتجات", shipping: "الشحن", discount: "الخصم", paid: "الدفع", delivery: "بيانات التوصيل", recipient: "المستلم", address: "عنوان الشحن", phone: "الهاتف", tracking: "تتبع الشحنة", copy: "نسخ", copied: "تم النسخ", support: "هل تحتاج مساعدة؟", supportHint: "اذكر رقم الطلب عند التواصل مع الدعم.", contact: "تواصل مع الدعم", package: "العبوة", perPackage: "وزن العبوة", quantity: "عدد العبوات", cancelled: "تم إيقاف هذا الطلب.", orderDate: "تاريخ الطلب" },
  tr: { back: "Siparişlere dön", eyebrow: "Sipariş ayrıntıları", current: "Güncel durum", next: "Sonraki adım", nextHint: "Sipariş durumu değiştiğinde bu sayfa güncellenir.", items: "Sipariş ürünleri", summary: "Ödeme özeti", subtotal: "Ürünler", shipping: "Kargo", discount: "İndirim", paid: "Ödeme", delivery: "Teslimat bilgileri", recipient: "Alıcı", address: "Teslimat adresi", phone: "Telefon", tracking: "Kargo takibi", copy: "Kopyala", copied: "Kopyalandı", support: "Yardıma mı ihtiyacınız var?", supportHint: "Destekle iletişimde sipariş numarasını paylaşın.", contact: "Destekle iletişim", package: "Paket", perPackage: "Paket ağırlığı", quantity: "Paket adedi", cancelled: "Bu sipariş durduruldu.", orderDate: "Sipariş tarihi" },
}
const c = computed(() => copyByLocale[locale.value] || copyByLocale.en)
const orderId = computed(() => String(route.params.id || ""))
const loginHref = computed(() => localePath({ path: "/login", query: { redirect: route.fullPath } }))
const currentStep = computed(() => Math.max(0, steps.indexOf(order.value?.status)))
const isStopped = computed(() => ["cancelled", "rejected", "payment_failed"].includes(order.value?.status))
const payment = computed(() => order.value?.payments?.[0] || null)
const addressLine = computed(() => {
  const a = order.value?.address || {}
  return [a.province, a.city, a.line1, a.line2, a.postal_code ? `${c.value.postal || "Postal code"}: ${a.postal_code}` : ""].filter(Boolean).join("، ")
})

let revision = 0
async function loadOrder() {
  const requestId = ++revision
  if (authStatus.value === "booting" || !orderId.value) {
    loading.value = authStatus.value === "booting"
    return
  }
  const id = orderId.value
  loading.value = order.value?.id !== id
  loadError.value = ""
  try {
    const data = await request("/api/v1/orders/" + id)
    if (requestId === revision) order.value = data
  } catch (err: any) {
    if (requestId !== revision) return
    order.value = null
    lastFetchError.value = err
    logDev("detail", err)
    loadError.value = messageFor(err)
  } finally {
    if (requestId === revision) loading.value = false
  }
}

watch([authStatus, orderId], () => void loadOrder(), { immediate: true })

function lineMeasure(item: any) {
  const basis = item.snapshot?.order_basis || item.order_basis
  if (basis === "quantity") return `${c.value.quantity}: ${item.quantity}`
  if (item.weight_g) return `${c.value.perPackage}: ${new Intl.NumberFormat(locale.value === "fa" ? "fa-IR" : locale.value).format(item.weight_g)} ${t("product.g")}`
  return `${c.value.quantity}: ${item.quantity || 1}`
}

function productName(item: any) {
  const raw = item?.snapshot?.name
  if (!raw) return t("meta.productTitle")
  if (typeof raw === "object") return raw[locale.value] || raw.fa || raw.en || t("meta.productTitle")
  try { const parsed = JSON.parse(raw); return parsed[locale.value] || parsed.fa || parsed.en || raw } catch { return raw }
}

async function copyTracking() {
  if (!order.value?.tracking_number || !import.meta.client) return
  await navigator.clipboard.writeText(order.value.tracking_number)
  copied.value = true
  window.setTimeout(() => { copied.value = false }, 1600)
}
</script>

<template>
  <section class="order-detail-page">
    <div class="container-page order-detail-shell">
      <div v-if="loading" class="order-skeleton" aria-live="polite">
        <span class="skeleton-line skeleton-line--sm" /><span class="skeleton-line skeleton-line--lg" /><div class="skeleton-card" />
      </div>

      <section v-else-if="loadError" class="order-error card" role="alert">
        <span class="order-error__icon">!</span><h1>{{ loadError }}</h1>
        <div class="order-error__actions"><button class="btn btn-primary" @click="loadOrder">{{ t("actions.retry") }}</button><NuxtLinkLocale :to="isAuthError(lastFetchError) ? loginHref : '/orders'" class="btn btn-ghost">{{ isAuthError(lastFetchError) ? t("nav.login") : t("nav.myOrders") }}</NuxtLinkLocale></div>
      </section>

      <template v-else-if="order">
        <NuxtLinkLocale to="/orders" class="order-back"><span aria-hidden="true">→</span>{{ c.back }}</NuxtLinkLocale>

        <header class="order-detail-head">
          <div>
            <p class="section-kicker">{{ c.eyebrow }}</p>
            <h1>{{ order.order_number }}</h1>
            <p class="order-detail-head__date">{{ c.orderDate }} · {{ formatDateTime(order.created_at) }}</p>
          </div>
          <div class="order-status-badge" :class="[`is-${order.status}`, { 'is-stopped': isStopped }]">
            <span class="order-status-badge__dot" />{{ t(`status.${order.status}`) }}
          </div>
        </header>

        <section class="journey card" :class="{ 'journey--stopped': isStopped }">
          <div class="journey__intro">
            <div><p>{{ c.current }}</p><h2>{{ t(`status.${order.status}`) }}</h2></div>
            <p class="journey__hint">{{ isStopped ? c.cancelled : c.nextHint }}</p>
          </div>
          <ol v-if="!isStopped" class="journey__steps">
            <li v-for="(step, index) in steps" :key="step" :class="{ 'is-done': index < currentStep, 'is-current': index === currentStep }">
              <span class="journey__marker"><svg v-if="index < currentStep" viewBox="0 0 20 20" aria-hidden="true"><path d="m5 10 3 3 7-7" /></svg><span v-else>{{ index + 1 }}</span></span>
              <span class="journey__label">{{ t(`status.${step}`) }}</span>
            </li>
          </ol>
        </section>

        <div class="order-detail-grid">
          <div class="order-detail-main">
            <SettlementPanel :key="order.id" :order="order" @update="order = $event" />
            <ReorderAction :order-id="order.id" class="card p-5" />
            <section class="detail-panel card">
              <div class="detail-panel__head"><div><p class="section-kicker">{{ order.items.length }} {{ c.package }}</p><h2>{{ c.items }}</h2></div></div>
              <article v-for="item in order.items" :key="item.id" class="order-line">
                <div class="order-line__image"><img :src="packagingPhotoSrc(item.snapshot?.packaging_code || 'gift')" :alt="productName(item)" width="112" height="112" /></div>
                <div class="order-line__body"><h3>{{ productName(item) }}</h3><p>{{ lineMeasure(item) }}</p><p>{{ c.quantity }}: {{ item.quantity || 1 }}</p></div>
                <strong>{{ formatMoney(item.line_total, order.currency) }}</strong>
              </article>
            </section>

            <section class="detail-panel card">
              <div class="detail-panel__head"><h2>{{ c.delivery }}</h2></div>
              <dl class="delivery-list">
                <div><dt>{{ c.recipient }}</dt><dd>{{ order.address?.full_name || [order.customer?.first_name, order.customer?.last_name].filter(Boolean).join(' ') }}</dd></div>
                <div><dt>{{ c.phone }}</dt><dd dir="ltr">{{ order.address?.phone || order.customer?.phone }}</dd></div>
                <div class="delivery-list__wide"><dt>{{ c.address }}</dt><dd>{{ addressLine }}</dd></div>
                <div v-if="order.tracking_number" class="delivery-list__wide"><dt>{{ c.tracking }}</dt><dd class="tracking-code"><code>{{ order.tracking_number }}</code><button type="button" @click="copyTracking">{{ copied ? c.copied : c.copy }}</button></dd></div>
              </dl>
            </section>
          </div>

          <aside class="order-detail-aside">
            <section class="summary-card card">
              <h2>{{ c.summary }}</h2>
              <dl>
                <div><dt>{{ c.subtotal }}</dt><dd>{{ formatMoney(order.subtotal, order.currency) }}</dd></div>
                <div><dt>{{ c.shipping }}</dt><dd>{{ Number(order.shipping_cost) ? formatMoney(order.shipping_cost, order.currency) : t("cart.freeShipping") }}</dd></div>
                <div v-if="Number(order.discount)"><dt>{{ c.discount }}</dt><dd class="is-discount">− {{ formatMoney(order.discount, order.currency) }}</dd></div>
                <div v-if="payment"><dt>{{ c.paid }}</dt><dd><span class="payment-pill" :class="`is-${payment.status}`">{{ t(`status.${payment.status}`) }}</span></dd></div>
              </dl>
              <div class="summary-card__total"><span>{{ t("cart.total") }}</span><strong>{{ formatMoney(order.total, order.currency) }}</strong></div>
            </section>
            <section class="support-card"><div class="support-card__icon">?</div><div><h3>{{ c.support }}</h3><p>{{ c.supportHint }}</p><NuxtLinkLocale to="/support">{{ c.contact }} <span aria-hidden="true">←</span></NuxtLinkLocale></div></section>
          </aside>
        </div>
      </template>
    </div>
  </section>
</template>

<style scoped>
.order-detail-page{min-height:70vh;background:linear-gradient(180deg,color-mix(in srgb,var(--bg-soft) 60%,transparent),var(--bg) 25rem);padding:clamp(2rem,5vw,4.5rem) 0 6rem}.order-detail-shell{max-width:76rem}.order-back{display:inline-flex;align-items:center;gap:.55rem;color:var(--muted);font-size:.9rem;font-weight:600;margin-bottom:2rem;transition:.2s}.order-back:hover{color:var(--accent);transform:translateX(3px)}.order-detail-head{display:flex;justify-content:space-between;align-items:flex-end;gap:2rem;margin-bottom:2rem}.order-detail-head h1{font-size:clamp(2rem,4vw,3.35rem);margin-top:.35rem}.order-detail-head__date{color:var(--muted);margin-top:.35rem}.order-status-badge{display:flex;align-items:center;gap:.55rem;padding:.7rem 1rem;border-radius:99px;background:color-mix(in srgb,var(--accent-2) 13%,var(--surface));color:var(--accent-2);font-size:.88rem;font-weight:700;border:1px solid color-mix(in srgb,var(--accent-2) 28%,transparent);white-space:nowrap}.order-status-badge__dot{width:.55rem;height:.55rem;border-radius:50%;background:currentColor;box-shadow:0 0 0 4px color-mix(in srgb,currentColor 13%,transparent)}.order-status-badge.is-stopped{color:#b42318;background:#fff1ef;border-color:#f4c7c2}.journey{padding:clamp(1.35rem,3vw,2.25rem);margin-bottom:1.5rem;box-shadow:0 20px 60px -38px rgba(74,52,40,.4)}.journey__intro{display:flex;justify-content:space-between;align-items:end;gap:2rem}.journey__intro p:first-child{font-size:.76rem;font-weight:700;color:var(--gold);text-transform:uppercase;letter-spacing:.12em}.journey__intro h2{font-size:1.55rem;margin-top:.2rem}.journey__hint{color:var(--muted);font-size:.88rem;max-width:25rem}.journey__steps{display:grid;grid-template-columns:repeat(6,1fr);margin-top:2.25rem}.journey__steps li{position:relative;display:flex;flex-direction:column;align-items:center;text-align:center;gap:.65rem;color:var(--muted);font-size:.75rem}.journey__steps li:not(:last-child)::before{content:"";position:absolute;top:.92rem;inset-inline-start:50%;width:100%;height:2px;background:var(--line)}.journey__steps li.is-done:not(:last-child)::before{background:var(--accent-2)}.journey__marker{position:relative;z-index:1;width:1.9rem;height:1.9rem;border-radius:50%;display:grid;place-items:center;background:var(--surface);border:2px solid var(--line);font-size:.7rem;font-weight:700}.is-done .journey__marker,.is-current .journey__marker{background:var(--accent-2);border-color:var(--accent-2);color:white}.is-current .journey__marker{box-shadow:0 0 0 6px color-mix(in srgb,var(--accent-2) 15%,transparent)}.is-current .journey__label{color:var(--text);font-weight:700}.journey__marker svg{width:1rem;fill:none;stroke:currentColor;stroke-width:2}.order-detail-grid{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(18rem,.85fr);gap:1.5rem;align-items:start}.order-detail-main{display:grid;gap:1.5rem}.detail-panel{padding:clamp(1.25rem,3vw,2rem);box-shadow:0 20px 60px -42px rgba(74,52,40,.45)}.detail-panel__head{display:flex;justify-content:space-between;align-items:center;padding-bottom:1.25rem;border-bottom:1px solid var(--line)}.detail-panel__head h2,.summary-card h2{font-size:1.3rem}.order-line{display:grid;grid-template-columns:6.5rem minmax(0,1fr) auto;align-items:center;gap:1.2rem;padding:1.35rem 0}.order-line+.order-line{border-top:1px solid var(--line)}.order-line__image{aspect-ratio:1;border-radius:1.15rem;overflow:hidden;background:var(--bg-soft);border:1px solid var(--line)}.order-line__image img{width:100%;height:100%;object-fit:cover}.order-line__body h3{font-size:1.05rem}.order-line__body p{color:var(--muted);font-size:.85rem;margin-top:.2rem}.order-line>strong{font-size:.95rem;white-space:nowrap}.delivery-list{display:grid;grid-template-columns:1fr 1fr;gap:1.4rem 2rem;padding-top:1.5rem}.delivery-list__wide{grid-column:1/-1}.delivery-list dt{font-size:.76rem;color:var(--muted);margin-bottom:.35rem}.delivery-list dd{font-weight:600;line-height:1.8}.tracking-code{display:flex;align-items:center;gap:.8rem}.tracking-code code{direction:ltr;padding:.4rem .65rem;border-radius:.6rem;background:var(--bg-soft);font-size:.85rem}.tracking-code button{color:var(--accent);font-size:.78rem;font-weight:700}.order-detail-aside{display:grid;gap:1rem;position:sticky;top:7rem}.summary-card{padding:1.5rem;box-shadow:0 20px 60px -40px rgba(74,52,40,.5)}.summary-card>dl{display:grid;gap:1rem;margin:1.25rem 0;padding:1.25rem 0;border-block:1px solid var(--line)}.summary-card dl>div{display:flex;justify-content:space-between;gap:1rem;font-size:.88rem}.summary-card dt{color:var(--muted)}.is-discount{color:var(--accent-2)}.payment-pill{display:inline-flex;padding:.15rem .55rem;border-radius:99px;background:var(--bg-soft);font-size:.72rem;font-weight:700}.payment-pill.is-success{color:#28734c;background:#e9f6ef}.payment-pill.is-failed{color:#b42318;background:#fff1ef}.summary-card__total{display:flex;justify-content:space-between;align-items:end;gap:1rem}.summary-card__total span{font-size:.9rem}.summary-card__total strong{font-size:1.35rem;color:var(--accent)}.support-card{display:flex;gap:1rem;padding:1.25rem;border:1px dashed color-mix(in srgb,var(--gold) 55%,var(--line));border-radius:1.25rem;background:color-mix(in srgb,var(--gold) 7%,var(--surface))}.support-card__icon{width:2.3rem;height:2.3rem;flex:none;border-radius:50%;display:grid;place-items:center;background:var(--accent);color:white;font-weight:700}.support-card h3{font-size:.95rem}.support-card p{font-size:.78rem;color:var(--muted);margin:.25rem 0 .55rem}.support-card a{font-size:.8rem;color:var(--accent);font-weight:700}.order-error{max-width:38rem;margin:3rem auto;text-align:center;padding:3rem}.order-error__icon{display:grid;place-items:center;margin:auto;width:3rem;height:3rem;border-radius:50%;background:#fff1ef;color:#b42318;font-weight:800}.order-error h1{font-size:1.25rem;margin:1rem}.order-error__actions{display:flex;justify-content:center;gap:.75rem}.order-skeleton{display:grid;gap:1rem}.skeleton-line,.skeleton-card{display:block;border-radius:1rem;background:linear-gradient(90deg,var(--bg-soft),var(--surface),var(--bg-soft));background-size:200%;animation:shimmer 1.4s infinite}.skeleton-line--sm{width:10rem;height:1rem}.skeleton-line--lg{width:22rem;height:3.5rem}.skeleton-card{height:18rem;margin-top:2rem}@keyframes shimmer{to{background-position:-200% 0}}@media(max-width:850px){.order-detail-grid{grid-template-columns:1fr}.order-detail-aside{position:static}.journey__steps{overflow-x:auto;grid-template-columns:repeat(6,minmax(6.5rem,1fr));padding:0 .4rem 1rem}.journey__intro{align-items:start;flex-direction:column;gap:.6rem}.order-detail-head{align-items:start;flex-direction:column;gap:1rem}}@media(max-width:560px){.order-detail-page{padding-top:1.5rem}.order-line{grid-template-columns:4.7rem 1fr}.order-line>strong{grid-column:2}.delivery-list{grid-template-columns:1fr}.delivery-list__wide{grid-column:auto}.order-detail-head h1{font-size:1.75rem}.tracking-code{align-items:start;flex-direction:column}}@media print{.order-back,.support-card{display:none}.order-detail-page{padding:0;background:white}.order-detail-grid{grid-template-columns:1fr}.order-detail-aside{position:static}}
</style>
