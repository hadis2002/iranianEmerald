<script setup lang="ts">
const route = useRoute()
const { request } = useApi()
const { t, locale } = useI18n()
const { formatDateTime } = useFormatDate()
const ticket = ref<any>(null)
const body = ref('')
const loading = ref(true)
const sending = ref(false)
const error = ref('')
const thread = ref<HTMLElement | null>(null)
const input = ref<HTMLTextAreaElement | null>(null)
const detailsOpen = ref(false)
const { connected, last } = useTicketSocket(String(route.params.id))
const seen = new Set<string>()

const copy: Record<string, any> = {
  fa: { back: 'بازگشت به تیکت‌ها', support: 'تیم پشتیبانی نگین سبز', online: 'گفت‌وگوی زنده', offline: 'ارتباط لحظه‌ای قطع است', you: 'شما', placeholder: 'پیام خود را بنویسید…', send: 'ارسال پیام', sending: 'در حال ارسال…', hint: 'Enter برای ارسال · Shift + Enter برای خط جدید', details: 'اطلاعات درخواست', ref: 'کد پیگیری', category: 'دسته‌بندی', created: 'تاریخ ثبت', status: 'وضعیت', open: 'در حال پیگیری', closed: 'حل‌شده', waitingTitle: 'درخواست شما در حال بررسی است', waitingText: 'پاسخ جدید تیم پشتیبانی به‌صورت خودکار همین‌جا نمایش داده می‌شود.', resolvedTitle: 'این گفت‌وگو بسته شده است', resolvedText: 'اگر همچنان به کمک نیاز دارید، یک گفت‌وگوی جدید ایجاد کنید.', empty: 'گفت‌وگو را با یک پیام شروع کنید.', pending: 'در حال ارسال', failed: 'ارسال پیام انجام نشد. دوباره تلاش کنید.', today: 'امروز' },
  en: { back: 'Back to tickets', support: 'Negin Sabz Support', online: 'Live conversation', offline: 'Live connection is offline', you: 'You', placeholder: 'Write your message…', send: 'Send message', sending: 'Sending…', hint: 'Enter to send · Shift + Enter for a new line', details: 'Request details', ref: 'Reference', category: 'Category', created: 'Created', status: 'Status', open: 'In progress', closed: 'Resolved', waitingTitle: 'We are reviewing your request', waitingText: 'New support replies will appear here automatically.', resolvedTitle: 'This conversation is closed', resolvedText: 'Start a new conversation if you still need help.', empty: 'Start the conversation with a message.', pending: 'Sending', failed: 'Your message could not be sent. Please try again.', today: 'Today' },
  ar: { back: 'العودة إلى التذاكر', support: 'فريق دعم نگین سبز', online: 'محادثة مباشرة', offline: 'الاتصال المباشر غير متاح', you: 'أنت', placeholder: 'اكتب رسالتك…', send: 'إرسال الرسالة', sending: 'جارٍ الإرسال…', hint: 'Enter للإرسال · Shift + Enter لسطر جديد', details: 'تفاصيل الطلب', ref: 'المرجع', category: 'الفئة', created: 'تاريخ الإنشاء', status: 'الحالة', open: 'قيد المتابعة', closed: 'تم الحل', waitingTitle: 'طلبك قيد المراجعة', waitingText: 'ستظهر ردود الدعم الجديدة هنا تلقائيًا.', resolvedTitle: 'تم إغلاق هذه المحادثة', resolvedText: 'ابدأ محادثة جديدة إذا كنت لا تزال بحاجة للمساعدة.', empty: 'ابدأ المحادثة برسالة.', pending: 'جارٍ الإرسال', failed: 'تعذر إرسال الرسالة. حاول مرة أخرى.', today: 'اليوم' },
  tr: { back: 'Taleplere dön', support: 'Negin Sabz Destek', online: 'Canlı görüşme', offline: 'Canlı bağlantı çevrimdışı', you: 'Siz', placeholder: 'Mesajınızı yazın…', send: 'Mesaj gönder', sending: 'Gönderiliyor…', hint: 'Göndermek için Enter · Yeni satır için Shift + Enter', details: 'Talep bilgileri', ref: 'Referans', category: 'Kategori', created: 'Oluşturulma', status: 'Durum', open: 'Devam ediyor', closed: 'Çözüldü', waitingTitle: 'Talebinizi inceliyoruz', waitingText: 'Yeni destek yanıtları burada otomatik olarak görünür.', resolvedTitle: 'Bu görüşme kapatıldı', resolvedText: 'Hâlâ yardıma ihtiyacınız varsa yeni bir görüşme başlatın.', empty: 'Bir mesajla görüşmeyi başlatın.', pending: 'Gönderiliyor', failed: 'Mesaj gönderilemedi. Lütfen tekrar deneyin.', today: 'Bugün' },
}
const categories: Record<string, Record<string, string>> = {
  fa: { order: 'سفارش', payment: 'پرداخت', shipping: 'ارسال', wholesale: 'خرید عمده', export: 'صادرات', other: 'سایر' },
  en: { order: 'Order', payment: 'Payment', shipping: 'Delivery', wholesale: 'Wholesale', export: 'Export', other: 'Other' },
  ar: { order: 'الطلب', payment: 'الدفع', shipping: 'التوصيل', wholesale: 'الجملة', export: 'التصدير', other: 'أخرى' },
  tr: { order: 'Sipariş', payment: 'Ödeme', shipping: 'Teslimat', wholesale: 'Toptan', export: 'İhracat', other: 'Diğer' },
}
const c = computed(() => copy[locale.value] || copy.en)
const category = computed(() => categories[locale.value]?.[ticket.value?.category] || ticket.value?.category)
const isClosed = computed(() => ticket.value?.status === 'closed')

onMounted(async () => { await load(); loading.value = false; await scrollBottom(false) })
watch(last, async payload => { if (payload?.ticket) { mergeTicket(payload.ticket); await scrollBottom() } })
watch(() => ticket.value?.messages?.length, () => scrollBottom())

async function load() {
  ticket.value = await request(`/api/v1/tickets/${route.params.id}`)
  ;(ticket.value.messages || []).forEach((message: any) => seen.add(message.id))
}
function mergeTicket(next: any) {
  const optimistic = (ticket.value?.messages || []).filter((message: any) => String(message.id).startsWith('optimistic-'))
  ticket.value = { ...next, messages: [...(next.messages || []), ...optimistic.filter((pending: any) => !(next.messages || []).some((message: any) => message.body === pending.body))] }
  ;(next.messages || []).forEach((message: any) => seen.add(message.id))
}
async function scrollBottom(smooth = true) {
  await nextTick()
  thread.value?.scrollTo({ top: thread.value.scrollHeight, behavior: smooth ? 'smooth' : 'auto' })
}
async function send() {
  const text = body.value.trim()
  if (!text || sending.value || isClosed.value) return
  const optimisticId = `optimistic-${Date.now()}`
  ticket.value.messages.push({ id: optimisticId, body: text, is_admin: false, created_at: new Date().toISOString(), pending: true })
  body.value = ''
  sending.value = true
  error.value = ''
  await scrollBottom()
  try {
    const updated: any = await request(`/api/v1/tickets/${route.params.id}/messages`, { method: 'POST', body: { body: text } })
    ticket.value.messages = ticket.value.messages.filter((message: any) => message.id !== optimisticId)
    mergeTicket(updated)
  } catch (err: any) {
    ticket.value.messages = ticket.value.messages.filter((message: any) => message.id !== optimisticId)
    body.value = text
    error.value = err.message || c.value.failed
  } finally { sending.value = false; await scrollBottom(); input.value?.focus() }
}
function keydown(event: KeyboardEvent) { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); send() } }
</script>

<template>
  <section class="ticket-room">
    <div class="container-page room-shell">
      <NuxtLinkLocale to="/tickets" class="room-back"><svg viewBox="0 0 20 20" fill="none"><path d="m12.5 5-5 5 5 5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>{{ c.back }}</NuxtLinkLocale>

      <div v-if="loading" class="room-loading"><span /><span /><span /></div>
      <template v-else-if="ticket">
        <section class="room-layout">
          <article class="chat-panel">
            <header class="chat-header">
              <div class="chat-header__identity"><span class="support-avatar"><svg viewBox="0 0 24 24" fill="none"><path d="M5 7h14v9h-8l-5 4v-4H5V7Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M9 11h6M9 14h4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg><i :class="{ offline: !connected }" /></span><div><h1>{{ ticket.subject }}</h1><p>{{ c.support }} <span>·</span> {{ connected ? c.online : c.offline }}</p></div></div>
              <button class="details-toggle" @click="detailsOpen = !detailsOpen"><svg viewBox="0 0 20 20" fill="none"><circle cx="10" cy="10" r="7" stroke="currentColor" stroke-width="1.5"/><path d="M10 9.2v4M10 6.8h.01" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg><span>{{ c.details }}</span></button>
            </header>

            <div ref="thread" class="message-thread">
              <div class="conversation-notice" :class="{ resolved: isClosed }"><span><svg v-if="!isClosed" viewBox="0 0 20 20" fill="none"><path d="M10 3.5a6.5 6.5 0 1 0 6.5 6.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/><path d="M10 6.5V10l2.4 1.6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg><svg v-else viewBox="0 0 20 20" fill="none"><circle cx="10" cy="10" r="7" stroke="currentColor" stroke-width="1.5"/><path d="m7 10 2 2 4-4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></span><div><strong>{{ isClosed ? c.resolvedTitle : c.waitingTitle }}</strong><p>{{ isClosed ? c.resolvedText : c.waitingText }}</p></div></div>
              <div v-if="!ticket.messages?.length" class="message-empty">{{ c.empty }}</div>
              <div v-for="message in ticket.messages" :key="message.id" class="message-line" :class="message.is_admin ? 'from-support' : 'from-user'">
                <div v-if="message.is_admin" class="message-author"><span>{{ c.support.charAt(0) }}</span>{{ c.support }}</div>
                <div class="message-bubble"><p>{{ message.body }}</p><footer><time>{{ formatDateTime(message.created_at) }}</time><span v-if="message.pending" class="message-pending"><i />{{ c.pending }}</span><svg v-else-if="!message.is_admin" viewBox="0 0 20 20" fill="none"><path d="m4 10 3 3 5-6M9 12.5l1.5 1.5L16 7" stroke="currentColor" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/></svg></footer></div>
              </div>
            </div>

            <footer v-if="!isClosed" class="chat-composer">
              <div class="composer-box" :class="{ focused: body }"><textarea ref="input" v-model="body" rows="1" :placeholder="c.placeholder" @keydown="keydown" /><button :disabled="!body.trim() || sending" :aria-label="c.send" @click="send"><svg viewBox="0 0 20 20" fill="none"><path d="m3.5 4 13 6-13 6 2-6-2-6Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M5.5 10h8" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg><span>{{ sending ? c.sending : c.send }}</span></button></div>
              <p v-if="error" class="send-error">{{ error }}</p><p v-else class="composer-hint">{{ c.hint }}</p>
            </footer>
          </article>

          <aside class="ticket-details" :class="{ open: detailsOpen }">
            <header><h2>{{ c.details }}</h2><button @click="detailsOpen = false"><svg viewBox="0 0 20 20" fill="none"><path d="m5 5 10 10M15 5 5 15" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></button></header>
            <div class="status-summary" :class="{ resolved: isClosed }"><span><i />{{ isClosed ? c.closed : c.open }}</span><p>{{ isClosed ? c.resolvedText : c.waitingText }}</p></div>
            <dl><div><dt>{{ c.ref }}</dt><dd dir="ltr">{{ ticket.ticket_number }}</dd></div><div><dt>{{ c.category }}</dt><dd>{{ category }}</dd></div><div><dt>{{ c.created }}</dt><dd>{{ formatDateTime(ticket.created_at) }}</dd></div><div><dt>{{ c.status }}</dt><dd>{{ isClosed ? c.closed : c.open }}</dd></div></dl>
          </aside>
        </section>
        <Transition name="veil"><button v-if="detailsOpen" class="details-veil" aria-label="Close" @click="detailsOpen = false" /></Transition>
      </template>
    </div>
  </section>
</template>

<style scoped>
.ticket-room{padding:1.2rem 0 3rem;background:radial-gradient(circle at 50% 0,color-mix(in srgb,var(--gold) 7%,transparent),transparent 25rem)}.room-shell{max-width:76rem}.room-back{width:max-content;display:flex;align-items:center;gap:.4rem;margin-bottom:.9rem;color:var(--muted);font-size:.68rem;font-weight:800;transition:.18s}.room-back:hover{color:var(--gold);transform:translateX(-2px)}.room-back svg{width:.9rem}.room-layout{display:grid;grid-template-columns:minmax(0,1fr) 17rem;overflow:hidden;border:1px solid var(--line);border-radius:1.2rem;background:var(--surface);box-shadow:0 28px 75px -55px rgba(28,16,12,.8)}.chat-panel{min-width:0;display:grid;grid-template-rows:auto minmax(18rem,1fr) auto;min-height:min(44rem,calc(100dvh - 12rem))}.chat-header{display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:1rem 1.2rem;border-bottom:1px solid var(--line);background:color-mix(in srgb,var(--surface) 95%,var(--gold))}.chat-header__identity{min-width:0;display:flex;align-items:center;gap:.8rem}.support-avatar{position:relative;width:2.8rem;height:2.8rem;display:grid;place-items:center;flex:none;border-radius:.85rem;background:linear-gradient(145deg,color-mix(in srgb,var(--gold) 17%,var(--bg-soft)),var(--bg-soft));color:var(--gold)}.support-avatar svg{width:1.35rem}.support-avatar i{position:absolute;right:-.08rem;bottom:-.08rem;width:.65rem;height:.65rem;border:2px solid var(--surface);border-radius:50%;background:#43a66b}.support-avatar i.offline{background:#a7a19d}.chat-header h1{overflow:hidden;font-size:.92rem;font-weight:900;text-overflow:ellipsis;white-space:nowrap}.chat-header p{margin-top:.18rem;color:var(--muted);font-size:.6rem}.chat-header p span{margin:0 .2rem}.details-toggle{display:none;align-items:center;gap:.35rem;padding:.5rem .65rem;border:1px solid var(--line);border-radius:.65rem;color:var(--muted);font-size:.64rem;font-weight:800}.details-toggle svg{width:.95rem}.message-thread{overflow-y:auto;scrollbar-width:thin;display:flex;flex-direction:column;gap:.85rem;padding:1rem 1.2rem;background:linear-gradient(180deg,color-mix(in srgb,var(--bg-soft) 58%,var(--surface)),var(--surface) 14rem)}.conversation-notice{display:flex;align-items:flex-start;gap:.65rem;max-width:35rem;margin:0 auto .35rem;padding:.75rem .9rem;border:1px solid color-mix(in srgb,var(--gold) 22%,var(--line));border-radius:.8rem;background:color-mix(in srgb,var(--gold) 6%,var(--surface));color:var(--gold)}.conversation-notice.resolved{border-color:color-mix(in srgb,#438f66 22%,var(--line));background:color-mix(in srgb,#438f66 6%,var(--surface));color:#438f66}.conversation-notice>span{width:1.6rem;height:1.6rem;display:grid;place-items:center;flex:none}.conversation-notice svg{width:1.05rem}.conversation-notice strong{font-size:.66rem;font-weight:900}.conversation-notice p{margin-top:.12rem;color:var(--muted);font-size:.57rem;line-height:1.6}.message-line{max-width:min(76%,36rem)}.message-line.from-user{align-self:flex-end}.message-line.from-support{align-self:flex-start}.message-author{display:flex;align-items:center;gap:.35rem;margin:0 0 .3rem .2rem;color:var(--muted);font-size:.56rem;font-weight:800}.message-author span{width:1.25rem;height:1.25rem;display:grid;place-items:center;border-radius:50%;background:color-mix(in srgb,var(--gold) 16%,var(--bg-soft));color:var(--gold);font-size:.5rem}.message-bubble{padding:.72rem .85rem;border:1px solid var(--line);border-radius:1rem 1rem 1rem .3rem;background:var(--surface);box-shadow:0 7px 20px -18px rgba(0,0,0,.7)}.from-user .message-bubble{border-color:color-mix(in srgb,var(--accent) 58%,var(--line));border-radius:1rem 1rem .3rem 1rem;background:linear-gradient(135deg,var(--accent),color-mix(in srgb,var(--accent) 85%,#5a1b28));color:#fff}.message-bubble>p{white-space:pre-wrap;font-size:.73rem;line-height:1.9}.message-bubble footer{display:flex;align-items:center;justify-content:flex-end;gap:.3rem;margin-top:.3rem;color:var(--muted);font-size:.52rem}.from-user .message-bubble footer{color:rgba(255,255,255,.7)}.message-bubble footer svg{width:.8rem}.message-pending{display:flex;align-items:center;gap:.25rem}.message-pending i{width:.35rem;height:.35rem;border-radius:50%;background:currentColor;animation:pulse 1s infinite}.message-empty{margin:auto;color:var(--muted);font-size:.7rem}.chat-composer{padding:.8rem 1rem;border-top:1px solid var(--line);background:var(--surface)}.composer-box{display:flex;align-items:flex-end;gap:.65rem;padding:.45rem .5rem .45rem .75rem;border:1px solid var(--line);border-radius:.9rem;background:var(--bg);transition:.18s}.composer-box:focus-within{border-color:color-mix(in srgb,var(--gold) 55%,var(--line));box-shadow:0 0 0 3px color-mix(in srgb,var(--gold) 8%,transparent)}.composer-box textarea{min-height:2.2rem;max-height:8rem;flex:1;resize:none;padding:.55rem 0;background:transparent;outline:0;color:var(--text);font-size:.72rem;line-height:1.6}.composer-box button{min-height:2.3rem;display:flex;align-items:center;justify-content:center;gap:.35rem;padding:.55rem .75rem;border-radius:.65rem;background:var(--accent);color:#fff;font-size:.64rem;font-weight:850;transition:.18s}.composer-box button:disabled{opacity:.38}.composer-box button:not(:disabled):hover{transform:translateY(-1px);filter:brightness(1.08)}.composer-box button svg{width:.95rem}.composer-hint,.send-error{margin:.35rem .3rem 0;color:var(--muted);font-size:.52rem}.send-error{color:#b42318}.ticket-details{padding:1.1rem;border-inline-start:1px solid var(--line);background:color-mix(in srgb,var(--bg-soft) 55%,var(--surface))}.ticket-details header{display:flex;align-items:center;justify-content:space-between}.ticket-details h2{font-size:.78rem;font-weight:900}.ticket-details header button{display:none}.status-summary{margin-top:1rem;padding:.8rem;border:1px solid color-mix(in srgb,var(--accent) 18%,var(--line));border-radius:.8rem;background:color-mix(in srgb,var(--accent) 5%,var(--surface))}.status-summary>span{display:flex;align-items:center;gap:.4rem;color:var(--accent);font-size:.66rem;font-weight:900}.status-summary>span i{width:.45rem;height:.45rem;border-radius:50%;background:currentColor;box-shadow:0 0 0 3px color-mix(in srgb,currentColor 10%,transparent)}.status-summary p{margin-top:.35rem;color:var(--muted);font-size:.55rem;line-height:1.65}.status-summary.resolved{border-color:color-mix(in srgb,#438f66 20%,var(--line));background:color-mix(in srgb,#438f66 5%,var(--surface))}.status-summary.resolved>span{color:#438f66}.ticket-details dl{display:grid;gap:0;margin-top:1rem}.ticket-details dl>div{display:grid;gap:.25rem;padding:.75rem 0;border-bottom:1px solid color-mix(in srgb,var(--line) 75%,transparent)}.ticket-details dt{color:var(--muted);font-size:.56rem}.ticket-details dd{overflow-wrap:anywhere;font-size:.65rem;font-weight:800}.room-loading{display:grid;gap:.6rem}.room-loading span{height:5rem;border-radius:1rem;background:var(--bg-soft)}.room-loading span:nth-child(2){height:24rem}.details-veil{display:none}.veil-enter-active,.veil-leave-active{transition:.2s}.veil-enter-from,.veil-leave-to{opacity:0}@keyframes pulse{50%{opacity:.3}}
@media(max-width:850px){.room-layout{grid-template-columns:1fr}.details-toggle{display:flex}.ticket-details{position:fixed;z-index:102;inset-block:0;inset-inline-end:0;width:min(20rem,88vw);padding:1.2rem;transform:translateX(105%);transition:.25s ease;box-shadow:-15px 0 50px rgba(0,0,0,.2)}[dir=rtl] .ticket-details{transform:translateX(-105%)}.ticket-details.open{transform:translateX(0)}.ticket-details header button{width:2rem;height:2rem;display:grid;place-items:center;border-radius:.6rem;color:var(--muted)}.ticket-details header svg{width:1rem}.details-veil{position:fixed;z-index:101;inset:0;display:block;background:rgba(20,13,10,.5);backdrop-filter:blur(3px)}}
/* The conversation frame stays fixed; only the message stream scrolls. */
.room-layout{height:min(42rem,calc(100dvh - 10.5rem));min-height:34rem}
.chat-panel{height:100%;min-height:0;grid-template-rows:auto minmax(0,1fr) auto;overflow:hidden}
.message-thread{min-height:0;overscroll-behavior:contain}
.ticket-details{min-height:0;overflow-y:auto}

/* Physical alignment is intentional and must not flip in RTL locales. */
.message-line{width:fit-content;align-self:auto}
.message-line.from-user{margin-right:0;margin-left:auto}
.message-line.from-support{margin-right:auto;margin-left:0}
.from-user .message-bubble{text-align:right}
.from-support .message-bubble{text-align:left}
.from-support .message-author{justify-content:flex-start;direction:ltr}

@media(max-width:600px){.ticket-room{padding-top:.7rem}.room-back{margin-bottom:.6rem}.room-layout{height:min(38rem,calc(100dvh - 8.5rem));min-height:29rem;margin-inline:-.25rem;border-radius:1rem}.chat-panel{height:100%;min-height:0;grid-template-rows:auto minmax(0,1fr) auto}.chat-header{padding:.75rem}.support-avatar{width:2.4rem;height:2.4rem}.chat-header h1{max-width:13rem;font-size:.76rem}.details-toggle span{display:none}.message-thread{min-height:0;max-height:none;padding:.8rem .7rem}.conversation-notice{margin-bottom:.2rem}.message-line{max-width:88%}.message-bubble>p{font-size:.69rem}.chat-composer{padding:.65rem}.composer-box button span{display:none}.composer-box button{width:2.4rem;padding:0}.composer-hint{display:none}}
</style>
