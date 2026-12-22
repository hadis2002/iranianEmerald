<script setup lang="ts">
const { t, locale } = useI18n()
const { formatDateTime } = useFormatDate()
const { request } = useApi()
const { user, loadMe } = useAuth()

const tickets = ref<any[]>([])
const loading = ref(true)
const sending = ref(false)
const requestedOrder = String(useRoute().query.order || "")
const composerOpen = ref(Boolean(requestedOrder))
const orderOptions = ref<any[]>([])
const error = ref('')
const query = ref('')
const filter = ref<'all' | 'open' | 'closed'>('all')
const form = reactive({ order_id: requestedOrder, category: 'order', subject: '', message: '' })

const copy: Record<string, any> = {
  fa: { title: 'پشتیبانی من', subtitle: 'سؤال یا مشکلی دارید؟ گفت‌وگوهای شما با تیم پشتیبانی اینجا در دسترس است.', new: 'گفت‌وگوی جدید', all: 'همه', open: 'در حال پیگیری', closed: 'حل‌شده', search: 'جست‌وجو در گفت‌وگوها…', noResult: 'گفت‌وگویی پیدا نشد', noResultHint: 'عبارت جست‌وجو یا فیلتر انتخابی را تغییر دهید.', empty: 'هنوز گفت‌وگویی ندارید', emptyHint: 'اگر درباره سفارش، پرداخت یا ارسال سؤالی دارید، ما کنار شما هستیم.', category: 'موضوع کلی', subject: 'عنوان درخواست', subjectHint: 'مثلاً: زمان ارسال سفارش من', message: 'توضیحات', messageHint: 'موضوع را با جزئیات کافی بنویسید تا سریع‌تر راهنمایی‌تان کنیم.', send: 'ارسال درخواست', sending: 'در حال ارسال…', cancel: 'انصراف', updated: 'آخرین به‌روزرسانی', messages: 'پیام', ref: 'کد پیگیری', openChat: 'مشاهده گفت‌وگو', startHint: 'معمولاً در ساعات کاری پاسخ می‌دهیم.', categories: { order: 'سفارش', payment: 'پرداخت', shipping: 'ارسال', wholesale: 'خرید عمده', export: 'صادرات', other: 'سایر' } },
  en: { title: 'My support', subtitle: 'Have a question? Find all your conversations with our support team here.', new: 'New conversation', all: 'All', open: 'In progress', closed: 'Resolved', search: 'Search conversations…', noResult: 'No conversations found', noResultHint: 'Try another search term or filter.', empty: 'No conversations yet', emptyHint: 'We are here if you need help with an order, payment, or delivery.', category: 'Topic', subject: 'Request title', subjectHint: 'e.g. When will my order arrive?', message: 'Details', messageHint: 'Share enough detail so we can help you faster.', send: 'Send request', sending: 'Sending…', cancel: 'Cancel', updated: 'Last updated', messages: 'messages', ref: 'Reference', openChat: 'View conversation', startHint: 'We usually respond during business hours.', categories: { order: 'Order', payment: 'Payment', shipping: 'Delivery', wholesale: 'Wholesale', export: 'Export', other: 'Other' } },
  ar: { title: 'الدعم الخاص بي', subtitle: 'لديك سؤال؟ تجد هنا جميع محادثاتك مع فريق الدعم.', new: 'محادثة جديدة', all: 'الكل', open: 'قيد المتابعة', closed: 'تم الحل', search: 'البحث في المحادثات…', noResult: 'لم يتم العثور على محادثة', noResultHint: 'جرّب عبارة بحث أو فلترًا آخر.', empty: 'لا توجد محادثات بعد', emptyHint: 'نحن هنا لمساعدتك في الطلب أو الدفع أو التوصيل.', category: 'الموضوع', subject: 'عنوان الطلب', subjectHint: 'مثلاً: متى يصل طلبي؟', message: 'التفاصيل', messageHint: 'اكتب التفاصيل اللازمة لنساعدك بشكل أسرع.', send: 'إرسال الطلب', sending: 'جارٍ الإرسال…', cancel: 'إلغاء', updated: 'آخر تحديث', messages: 'رسائل', ref: 'المرجع', openChat: 'عرض المحادثة', startHint: 'نرد عادة خلال ساعات العمل.', categories: { order: 'الطلب', payment: 'الدفع', shipping: 'التوصيل', wholesale: 'الجملة', export: 'التصدير', other: 'أخرى' } },
  tr: { title: 'Destek alanım', subtitle: 'Bir sorunuz mu var? Destek ekibiyle tüm görüşmeleriniz burada.', new: 'Yeni görüşme', all: 'Tümü', open: 'Devam ediyor', closed: 'Çözüldü', search: 'Görüşmelerde ara…', noResult: 'Görüşme bulunamadı', noResultHint: 'Arama ifadesini veya filtreyi değiştirin.', empty: 'Henüz görüşmeniz yok', emptyHint: 'Sipariş, ödeme veya teslimat konusunda yardıma ihtiyacınız varsa yanınızdayız.', category: 'Konu', subject: 'Talep başlığı', subjectHint: 'örn. Siparişim ne zaman gelir?', message: 'Ayrıntılar', messageHint: 'Daha hızlı yardımcı olmamız için ayrıntıları paylaşın.', send: 'Talebi gönder', sending: 'Gönderiliyor…', cancel: 'İptal', updated: 'Son güncelleme', messages: 'mesaj', ref: 'Referans', openChat: 'Görüşmeyi aç', startHint: 'Genellikle çalışma saatlerinde yanıt veririz.', categories: { order: 'Sipariş', payment: 'Ödeme', shipping: 'Teslimat', wholesale: 'Toptan', export: 'İhracat', other: 'Diğer' } },
}

const c = computed(() => copy[locale.value] || copy.en)
const counts = computed(() => ({
  all: tickets.value.length,
  open: tickets.value.filter(ticket => ticket.status !== 'closed').length,
  closed: tickets.value.filter(ticket => ticket.status === 'closed').length,
}))
const visibleTickets = computed(() => {
  const needle = query.value.trim().toLocaleLowerCase()
  return tickets.value.filter(ticket => {
    const statusMatch = filter.value === 'all' || (filter.value === 'closed' ? ticket.status === 'closed' : ticket.status !== 'closed')
    const searchMatch = !needle || [ticket.subject, ticket.ticket_number, ticket.messages?.at(-1)?.body].some(value => String(value || '').toLocaleLowerCase().includes(needle))
    return statusMatch && searchMatch
  })
})
const categoryOptions = computed(() => [
  ...Object.entries(c.value.categories).map(([value, label]) => ({ value, label })),
  ...["delayed","missing","damage","shortage","quality","hygiene","mismatch","wrong_payment","contract","documents","refunds","request"]
    .map(value => ({value,label:t("workflow."+value)})),
])

onMounted(async () => {
  await loadMe()
  if (!user.value) {
    await navigateTo(useLocalePath()({ path: '/login', query: { redirect: '/tickets' } }))
    return
  }
  try {
    const [ticketsData, orders] = await Promise.all([request<any[]>('/api/v1/tickets'), request<any[]>('/api/v1/orders')])
    tickets.value = ticketsData
    orderOptions.value = orders
  } catch { error.value=t("errors.offline") }
  finally { loading.value = false }
})

async function submit() {
  error.value = ''
  sending.value = true
  try {
    const ticket: any = await request('/api/v1/tickets', { method: 'POST', body: {...form,order_id:form.order_id || null} })
    await navigateTo(useLocalePath()(`/tickets/${ticket.id}`))
  } catch (err: any) { error.value = err.message || t('errors.generic') }
  finally { sending.value = false }
}
</script>

<template>
  <section class="support-hub">
    <div class="container-page support-shell">
      <header class="support-header">
        <div class="support-header__copy">
          <span class="support-mark" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none"><path d="M5 6.5h14v9H11l-5 4v-4H5v-9Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M9 10h6M9 13h4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></span>
          <div><h1>{{ c.title }}</h1><p>{{ c.subtitle }}</p></div>
        </div>
        <button class="new-ticket-button" @click="composerOpen = true"><svg viewBox="0 0 20 20" fill="none"><path d="M10 4v12M4 10h12" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>{{ c.new }}</button>
      </header>

      <section class="support-toolbar">
        <nav class="support-filters" aria-label="Ticket filters">
          <button v-for="key in (['all', 'open', 'closed'] as const)" :key="key" :class="{ active: filter === key }" @click="filter = key">
            {{ c[key] }} <span>{{ counts[key] }}</span>
          </button>
        </nav>
        <label class="support-search"><svg viewBox="0 0 20 20" fill="none"><circle cx="9" cy="9" r="5.5" stroke="currentColor" stroke-width="1.5"/><path d="m13 13 3.5 3.5" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg><input v-model="query" :placeholder="c.search" /></label>
      </section>

      <div v-if="loading" class="ticket-loading"><i v-for="n in 3" :key="n" /></div>
      <section v-else-if="visibleTickets.length" class="conversation-list">
        <NuxtLinkLocale v-for="ticket in visibleTickets" :key="ticket.id" :to="`/tickets/${ticket.id}`" class="conversation-row">
          <span class="conversation-avatar" :class="{ resolved: ticket.status === 'closed' }"><svg viewBox="0 0 20 20" fill="none"><path d="M3.5 4.5h13v8.2H9l-3.8 3.1v-3.1H3.5V4.5Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg></span>
          <div class="conversation-content">
            <div class="conversation-heading"><h2>{{ ticket.subject }}</h2><time>{{ formatDateTime(ticket.messages?.at(-1)?.created_at || ticket.created_at) }}</time></div>
            <p class="conversation-preview">{{ ticket.messages?.at(-1)?.body }}</p>
            <div class="conversation-meta"><span class="conversation-status" :class="{ resolved: ticket.status === 'closed' }"><i />{{ ticket.status === 'closed' ? c.closed : c.open }}</span><span>{{ c.categories[ticket.category] || ticket.category }}</span><span>{{ ticket.messages?.length || 0 }} {{ c.messages }}</span><span dir="ltr">{{ ticket.ticket_number }}</span></div>
          </div>
          <span class="conversation-arrow" :aria-label="c.openChat"><svg viewBox="0 0 20 20" fill="none"><path d="m12.5 5-5 5 5 5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
        </NuxtLinkLocale>
      </section>
      <section v-else class="support-empty">
        <span class="support-empty__art"><svg viewBox="0 0 32 32" fill="none"><path d="M6 7h20v13H15l-6 5v-5H6V7Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M11 12h10M11 16h7" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg></span>
        <h2>{{ query || filter !== 'all' ? c.noResult : c.empty }}</h2>
        <p>{{ query || filter !== 'all' ? c.noResultHint : c.emptyHint }}</p>
        <button v-if="!query && filter === 'all'" class="new-ticket-button" @click="composerOpen = true">{{ c.new }}</button>
      </section>
    </div>

    <Transition name="modal-fade">
      <div v-if="composerOpen" class="ticket-modal" role="dialog" aria-modal="true" @click.self="composerOpen = false">
        <form class="ticket-modal__panel" @submit.prevent="submit">
          <header><div><span>{{ c.new }}</span><p>{{ c.startHint }}</p></div><button type="button" :aria-label="c.cancel" @click="composerOpen = false"><svg viewBox="0 0 20 20" fill="none"><path d="m5 5 10 10M15 5 5 15" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button></header>
          <div class="ticket-modal__body">
            <label>{{ t("orders.number") }}<select v-model="form.order_id" class="field"><option value="">—</option><option v-for="order in orderOptions" :key="order.id" :value="order.id">{{ order.order_number }}</option></select></label>
            <label><span>{{ c.category }}</span><AppSelect v-model="form.category" :options="categoryOptions" /></label>
            <label><span>{{ c.subject }}</span><input v-model="form.subject" required class="field" :placeholder="c.subjectHint" /></label>
            <label><span>{{ c.message }}</span><textarea v-model="form.message" required class="field" rows="5" :placeholder="c.messageHint" /></label>
            <p v-if="error" class="ticket-error">{{ error }}</p>
          </div>
          <footer><button type="button" class="modal-cancel" @click="composerOpen = false">{{ c.cancel }}</button><button class="new-ticket-button" :disabled="sending">{{ sending ? c.sending : c.send }}</button></footer>
        </form>
      </div>
    </Transition>
  </section>
</template>

<style scoped>
.support-hub{padding:clamp(1.5rem,4vw,3.5rem) 0 3rem;background:radial-gradient(circle at 50% 0,color-mix(in srgb,var(--gold) 8%,transparent),transparent 24rem)}
.support-shell{max-width:70rem}.support-header{display:flex;align-items:center;justify-content:space-between;gap:2rem;padding:1.4rem 0 1.7rem;border-bottom:1px solid var(--line)}.support-header__copy{display:flex;align-items:center;gap:1rem}.support-mark{width:3.3rem;height:3.3rem;display:grid;place-items:center;flex:none;border:1px solid color-mix(in srgb,var(--gold) 30%,var(--line));border-radius:1.05rem;background:linear-gradient(145deg,color-mix(in srgb,var(--gold) 15%,var(--surface)),var(--surface));color:var(--gold);box-shadow:0 14px 35px -25px var(--gold)}.support-mark svg{width:1.65rem}.support-header h1{font-size:clamp(1.55rem,3vw,2.25rem);font-weight:900;letter-spacing:-.03em}.support-header p{max-width:40rem;margin-top:.3rem;color:var(--muted);font-size:.78rem;line-height:1.8}.new-ticket-button{min-height:2.75rem;display:inline-flex;align-items:center;justify-content:center;gap:.45rem;padding:.7rem 1rem;border-radius:.8rem;background:linear-gradient(135deg,var(--accent),color-mix(in srgb,var(--accent) 78%,#6f1d2d));color:#fff;font-size:.76rem;font-weight:850;box-shadow:0 12px 25px -16px var(--accent);transition:.2s}.new-ticket-button:hover{transform:translateY(-1px);filter:brightness(1.06)}.new-ticket-button:disabled{opacity:.65;transform:none}.new-ticket-button svg{width:1rem}.support-toolbar{display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:1.25rem 0}.support-filters{display:flex;gap:.25rem;padding:.25rem;border:1px solid var(--line);border-radius:.8rem;background:var(--surface)}.support-filters button{display:flex;align-items:center;gap:.45rem;padding:.55rem .75rem;border-radius:.6rem;color:var(--muted);font-size:.7rem;font-weight:800;transition:.18s}.support-filters button span{min-width:1.25rem;padding:.08rem .3rem;border-radius:99px;background:var(--bg-soft);font-size:.58rem;text-align:center}.support-filters button.active{background:var(--text);color:var(--surface);box-shadow:0 5px 14px -10px var(--text)}.support-filters button.active span{background:color-mix(in srgb,var(--surface) 18%,transparent);color:inherit}.support-search{width:min(20rem,100%);height:2.8rem;display:flex;align-items:center;gap:.55rem;padding:0 .8rem;border:1px solid var(--line);border-radius:.8rem;background:var(--surface);color:var(--muted);transition:.18s}.support-search:focus-within{border-color:color-mix(in srgb,var(--gold) 55%,var(--line));box-shadow:0 0 0 3px color-mix(in srgb,var(--gold) 9%,transparent)}.support-search svg{width:1rem;flex:none}.support-search input{width:100%;background:transparent;outline:0;color:var(--text);font-size:.72rem}.conversation-list{overflow:hidden;border:1px solid var(--line);border-radius:1.15rem;background:var(--surface);box-shadow:0 22px 55px -48px rgba(35,20,15,.75)}.conversation-row{position:relative;display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;gap:1rem;padding:1.1rem 1.2rem;border-bottom:1px solid color-mix(in srgb,var(--line) 75%,transparent);transition:.2s}.conversation-row:last-child{border-bottom:0}.conversation-row:hover{z-index:1;background:color-mix(in srgb,var(--gold) 4%,var(--surface));box-shadow:inset 3px 0 var(--gold)}[dir=rtl] .conversation-row:hover{box-shadow:inset -3px 0 var(--gold)}.conversation-avatar{width:2.8rem;height:2.8rem;display:grid;place-items:center;border-radius:.85rem;background:color-mix(in srgb,var(--accent) 10%,var(--surface));color:var(--accent)}.conversation-avatar.resolved{background:color-mix(in srgb,#438f66 11%,var(--surface));color:#438f66}.conversation-avatar svg{width:1.3rem}.conversation-content{min-width:0}.conversation-heading{display:flex;align-items:center;justify-content:space-between;gap:1rem}.conversation-heading h2{overflow:hidden;font-size:.86rem;font-weight:850;text-overflow:ellipsis;white-space:nowrap}.conversation-heading time{flex:none;color:var(--muted);font-size:.58rem}.conversation-preview{overflow:hidden;margin-top:.28rem;color:var(--muted);font-size:.68rem;line-height:1.7;text-overflow:ellipsis;white-space:nowrap}.conversation-meta{display:flex;align-items:center;flex-wrap:wrap;gap:.35rem .8rem;margin-top:.48rem;color:var(--muted);font-size:.58rem}.conversation-status{display:inline-flex;align-items:center;gap:.3rem;color:var(--accent);font-weight:800}.conversation-status i{width:.4rem;height:.4rem;border-radius:50%;background:currentColor;box-shadow:0 0 0 3px color-mix(in srgb,currentColor 10%,transparent)}.conversation-status.resolved{color:#438f66}.conversation-arrow{width:2rem;height:2rem;display:grid;place-items:center;border-radius:50%;color:var(--muted);transition:.18s}.conversation-arrow svg{width:1rem}.conversation-row:hover .conversation-arrow{background:var(--bg-soft);color:var(--gold);transform:translateX(-2px)}.ticket-loading{display:grid;gap:.5rem}.ticket-loading i{height:7rem;border-radius:1rem;background:linear-gradient(100deg,var(--bg-soft) 20%,var(--surface) 40%,var(--bg-soft) 60%);background-size:220%;animation:loading 1.4s infinite}.support-empty{min-height:22rem;display:grid;place-items:center;align-content:center;padding:2rem;text-align:center;border:1px dashed color-mix(in srgb,var(--line) 80%,var(--gold));border-radius:1.1rem;background:color-mix(in srgb,var(--surface) 75%,transparent)}.support-empty__art{width:4.5rem;height:4.5rem;display:grid;place-items:center;border-radius:1.3rem;background:var(--bg-soft);color:var(--gold)}.support-empty__art svg{width:2.3rem}.support-empty h2{margin-top:1rem;font-size:1rem;font-weight:850}.support-empty p{max-width:28rem;margin:.35rem 0 1rem;color:var(--muted);font-size:.72rem;line-height:1.8}.ticket-modal{position:fixed;z-index:100;inset:0;display:grid;place-items:center;padding:1rem;background:rgba(17,11,8,.62);backdrop-filter:blur(6px)}.ticket-modal__panel{width:min(36rem,100%);overflow:hidden;border:1px solid color-mix(in srgb,var(--gold) 25%,var(--line));border-radius:1.2rem;background:var(--surface);box-shadow:0 30px 90px rgba(0,0,0,.28)}.ticket-modal__panel header{display:flex;align-items:flex-start;justify-content:space-between;padding:1.15rem 1.2rem;border-bottom:1px solid var(--line);background:linear-gradient(130deg,color-mix(in srgb,var(--gold) 8%,var(--surface)),var(--surface))}.ticket-modal__panel header span{font-size:1rem;font-weight:900}.ticket-modal__panel header p{margin-top:.25rem;color:var(--muted);font-size:.64rem}.ticket-modal__panel header button{width:2rem;height:2rem;display:grid;place-items:center;border-radius:.6rem;color:var(--muted)}.ticket-modal__panel header button:hover{background:var(--bg-soft);color:var(--text)}.ticket-modal__panel header svg{width:1rem}.ticket-modal__body{display:grid;gap:.9rem;padding:1.2rem}.ticket-modal__body label{display:grid;gap:.4rem;color:var(--muted);font-size:.66rem;font-weight:800}.ticket-modal__body textarea{min-height:8rem;resize:vertical}.ticket-modal__panel footer{display:flex;justify-content:flex-end;gap:.55rem;padding:.9rem 1.2rem;border-top:1px solid var(--line);background:color-mix(in srgb,var(--bg-soft) 55%,var(--surface))}.modal-cancel{padding:.65rem 1rem;color:var(--muted);font-size:.72rem;font-weight:800}.ticket-error{color:#b42318;font-size:.68rem}.modal-fade-enter-active,.modal-fade-leave-active{transition:.22s}.modal-fade-enter-active .ticket-modal__panel,.modal-fade-leave-active .ticket-modal__panel{transition:.22s}.modal-fade-enter-from,.modal-fade-leave-to{opacity:0}.modal-fade-enter-from .ticket-modal__panel,.modal-fade-leave-to .ticket-modal__panel{transform:translateY(12px) scale(.98)}@keyframes loading{to{background-position:-220%}}
@media(max-width:700px){.support-hub{padding-top:.75rem}.support-header{align-items:flex-start;flex-direction:column;gap:1rem;padding-bottom:1.2rem}.support-header__copy{align-items:flex-start}.support-mark{width:2.8rem;height:2.8rem;border-radius:.85rem}.support-header h1{font-size:1.35rem}.support-header p{font-size:.68rem}.support-header>.new-ticket-button{width:100%}.support-toolbar{align-items:stretch;flex-direction:column}.support-filters{width:100%}.support-filters button{flex:1;justify-content:center;padding-inline:.35rem}.support-search{width:100%}.conversation-row{gap:.7rem;padding:.9rem}.conversation-avatar{width:2.35rem;height:2.35rem;border-radius:.7rem}.conversation-heading{align-items:flex-start;flex-direction:column;gap:.1rem}.conversation-heading time{order:-1}.conversation-meta span:nth-last-child(-n+2){display:none}.conversation-arrow{display:none}.ticket-modal{align-items:end;padding:0}.ticket-modal__panel{max-height:92dvh;overflow:auto;border-radius:1.2rem 1.2rem 0 0}.ticket-modal__panel footer{position:sticky;bottom:0}}
</style>
