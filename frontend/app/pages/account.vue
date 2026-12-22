<script setup lang="ts">
import * as accountDetails from '../../i18n/account-details'
const alert = useAlert()
const { locale, t } = useI18n()
const { user, loadMe, logout, requestOtp, verifyOtp, linkPendingIdentity } = useAuth()
const { request } = useApi()

const copy: Record<string, any> = {
  fa: { eyebrow: "حساب کاربری", title: "پروفایل من", subtitle: "اطلاعات حساب، امنیت و دسترسی‌های ضروری شما در یک نمای ساده.", edit: "اطلاعات شخصی", editHint: "اطلاعات تماس شما برای سفارش‌ها و پشتیبانی استفاده می‌شود.", first: "نام", last: "نام خانوادگی", email: "ایمیل", phone: "شماره تماس", company: "نام شرکت (اختیاری)", save: "ذخیره تغییرات", saving: "در حال ذخیره…", saved: "تغییرات با موفقیت ذخیره شد.", overview: "نمای کلی", orders: "سفارش‌ها", tickets: "تیکت‌ها", unread: "اعلان خوانده‌نشده", quick: "دسترسی سریع", security: "امنیت حساب", securityHint: "روش‌های ورود و رمز عبور حساب را مدیریت کنید.", password: "رمز عبور", connected: "فعال", notSet: "تنظیم نشده", google: "حساب گوگل", linked: "متصل", notLinked: "متصل نیست", changePassword: "تغییر رمز عبور", setPassword: "تنظیم رمز عبور", currentPassword: "رمز عبور فعلی", newPassword: "رمز عبور جدید", confirmPassword: "تکرار رمز عبور جدید", passwordHint: "رمز عبور حداقل ۸ کاراکتر و شامل حرف و عدد باشد.", admin: "ورود به پنل مدیریت", verified: "ایمیل تأییدشده", customer: "مشتری", administrator: "مدیر سیستم", profile: "پروفایل", open: "مشاهده", mismatch: "تکرار رمز عبور با رمز جدید یکسان نیست.", passwordSaved: "رمز عبور با موفقیت به‌روزرسانی شد." },
  en: { eyebrow: "Your account", title: "My profile", subtitle: "Your essential account details, security and shortcuts in one clear view.", edit: "Personal information", editHint: "We use your contact details for orders and support.", first: "First name", last: "Last name", email: "Email", phone: "Phone", company: "Company (optional)", save: "Save changes", saving: "Saving…", saved: "Your changes were saved.", overview: "Overview", orders: "Orders", tickets: "Tickets", unread: "Unread notifications", quick: "Quick access", security: "Account security", securityHint: "Manage your sign-in methods and password.", password: "Password", connected: "Active", notSet: "Not set", google: "Google account", linked: "Connected", notLinked: "Not connected", changePassword: "Change password", setPassword: "Set a password", currentPassword: "Current password", newPassword: "New password", confirmPassword: "Confirm new password", passwordHint: "Use at least 8 characters with letters and numbers.", admin: "Open admin dashboard", verified: "Verified email", customer: "Customer", administrator: "Administrator", profile: "Profile", open: "View", mismatch: "The password confirmation does not match.", passwordSaved: "Your password was updated." },
}
const c = computed(() => copy[locale.value] || copy.en)
const form = reactive({ first_name: "", last_name: "", company: "", birth_date: "", country: "" })
const pw = reactive({ current_password: "", new_password: "", confirm: "" })
const stats = reactive({ orders: 0, tickets: 0, unread: 0 })
const activeSection = ref<"profile" | "addresses" | "preferences" | "security">("profile")
const addresses = ref<any[]>([])
const sessions = ref<any[]>([])
const preferences = reactive({ interface_locale: "fa", message_locale: "fa", email_transactional: true, in_app_transactional: true, marketing_email: false, newsletter: false, product_recommendations: false, cart_reminders: false })
const emailPreferences = reactive({ eligible: false, email_language: "auto", email_language_source: "default" })
const addressForm = reactive({ id: "", label: "", full_name: "", phone: "", country: "IR", province: "", city: "", postal_code: "", line1: "", line2: "", delivery_instructions: "", is_default: false })
const addressOpen = ref(false)
const phoneFlow = reactive({ phone: "", code: "", challenge_id: "", development_code: "", pending_token: "", step: "phone" as "phone" | "code" })
const accountCopy = computed(() => accountDetails[locale.value as keyof typeof accountDetails] || accountDetails.en)
const loading = ref(true)
const saving = ref(false)
const changingPassword = ref(false)
const savingEmailLanguage = ref(false)
const message = ref("")
const error = ref("")

const fullName = computed(() => [user.value?.first_name, user.value?.last_name].filter(Boolean).join(" ") || user.value?.email || "")
const initial = computed(() => String(user.value?.first_name || user.value?.email || "U").trim().charAt(0).toUpperCase())
const needsPassword = computed(() => !!user.value?.has_google && !user.value?.has_password)

onMounted(async () => {
  await loadMe()
  if (!user.value) { await navigateTo(useLocalePath()({ path: "/login", query: { redirect: "/account" } })); return }
  Object.assign(form, { first_name: user.value.first_name || "", last_name: user.value.last_name || "", company: user.value.company || "", birth_date: user.value.birth_date || "", country: user.value.country || "" })
  const results = await Promise.allSettled([request<any[]>("/api/v1/orders"), request<any[]>("/api/v1/tickets"), request<any>("/api/v1/notifications"), request<any[]>("/api/v1/account/addresses"), request<any>("/api/v1/account/preferences"), request<any[]>("/api/v1/auth/sessions"), request<any>("/api/v1/account/email-preferences")])
  stats.orders = results[0].status === "fulfilled" ? (results[0].value || []).length : 0
  stats.tickets = results[1].status === "fulfilled" ? (results[1].value || []).length : 0
  stats.unread = results[2].status === "fulfilled" ? Number(results[2].value?.unread || 0) : 0
  if (results[3].status === "fulfilled") addresses.value = results[3].value
  if (results[4].status === "fulfilled") Object.assign(preferences, results[4].value)
  if (results[5].status === "fulfilled") sessions.value = results[5].value.filter((item: any) => item.is_active)
  if (results[6].status === "fulfilled") Object.assign(emailPreferences, results[6].value)
  loading.value = false
})

function showSection(section: "profile" | "addresses" | "preferences" | "security") {
  activeSection.value = section
  nextTick(() => document.querySelector(`#account-${section}`)?.scrollIntoView({ behavior: "smooth", block: "start" }))
}

function editAddress(row?: any) {
  Object.assign(addressForm, row || { id: "", label: "", full_name: fullName.value, phone: user.value?.phone || "", country: "IR", province: "", city: "", postal_code: "", line1: "", line2: "", delivery_instructions: "", is_default: addresses.value.length === 0 })
  addressOpen.value = true
}
async function saveAddress() {
  const body = { ...addressForm }; const id = body.id; delete (body as any).id
  try { await request(`/api/v1/account/addresses${id ? `/${id}` : ""}`, { method: id ? "PATCH" : "POST", body }); addresses.value = await request("/api/v1/account/addresses"); addressOpen.value = false; alert.toast(accountCopy.value.done) }
  catch (err: any) { await alert.error(err?.message || c.value.error) }
}
async function removeAddress(row: any) { if (!await alert.confirm(accountCopy.value.confirmDelete, { destructive: true, confirmText: accountCopy.value.delete, cancelText: accountCopy.value.cancel })) return; await request(`/api/v1/account/addresses/${row.id}`, { method: "DELETE" }); addresses.value = addresses.value.filter(item => item.id !== row.id) }
async function makeDefault(row: any) { await request(`/api/v1/account/addresses/${row.id}/default`, { method: "POST" }); addresses.value = await request("/api/v1/account/addresses") }
async function savePreferences() { await request("/api/v1/account/preferences", { method: "PUT", body: { ...preferences } }); alert.toast(accountCopy.value.done) }
async function saveEmailLanguage() { savingEmailLanguage.value = true; try { const result = await request<any>("/api/v1/account/email-preferences", { method: "PUT", body: { email_language: emailPreferences.email_language } }); Object.assign(emailPreferences, result); alert.toast(accountCopy.value.done) } catch (err: any) { await alert.error(err?.message || t("alerts.genericError")) } finally { savingEmailLanguage.value = false } }
async function revokeSession(row: any) { if (!await alert.confirm(accountCopy.value.confirmRevoke, { destructive: true, confirmText: accountCopy.value.revoke, cancelText: accountCopy.value.cancel })) return; await request(`/api/v1/auth/sessions/${row.id}`, { method: "DELETE" }); sessions.value = sessions.value.filter(item => item.id !== row.id) }
async function sendPhoneCode() { try { const data: any = await requestOtp(phoneFlow.phone, "phone", "link_identity"); phoneFlow.challenge_id = data.challenge_id; phoneFlow.development_code = data.development_code || ""; phoneFlow.step = "code" } catch (err: any) { await alert.error(err?.message || t("alerts.genericError")) } }
async function confirmPhoneCode() { try { const data: any = await verifyOtp(phoneFlow.challenge_id, phoneFlow.code); await linkPendingIdentity(data.pending_token); await loadMe(); Object.assign(phoneFlow, { phone: "", code: "", challenge_id: "", development_code: "", pending_token: "", step: "phone" }); alert.toast(accountCopy.value.done) } catch (err: any) { await alert.error(err?.message || t("alerts.genericError")) } }

async function saveProfile() {
  error.value = ""; message.value = ""; saving.value = true
  try { await request("/api/v1/auth/me", { method: "PATCH", body: { ...form } }); await loadMe(); message.value = c.value.saved }
  catch (err: any) { error.value = err?.message || "خطایی رخ داد." }
  finally { saving.value = false }
}

async function changePassword() {
  error.value = ""; message.value = ""
  if (needsPassword.value && pw.new_password !== pw.confirm) { error.value = c.value.mismatch; return }
  changingPassword.value = true
  try {
    await request("/api/v1/auth/change-password", { method: "POST", body: needsPassword.value ? { new_password: pw.new_password } : { current_password: pw.current_password, new_password: pw.new_password } })
    Object.assign(pw, { current_password: "", new_password: "", confirm: "" }); await loadMe(); message.value = c.value.passwordSaved
  } catch (err: any) { error.value = err?.message || "خطایی رخ داد." }
  finally { changingPassword.value = false }
}
</script>

<template>
  <section v-if="user" class="account-page">
    <div class="container-page account-shell">
      <header class="account-hero">
        <div class="account-identity">
          <span class="account-avatar">{{ initial }}</span>
          <div><p class="section-kicker">{{ c.eyebrow }}</p><h1>{{ fullName }}</h1><p class="account-email">{{ user.email }}</p></div>
        </div>
        <div class="account-badges"><span><svg viewBox="0 0 20 20" fill="none"><path d="m6 10 2.5 2.5L14.5 6.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>{{ c.verified }}</span><span>{{ user.role === 'admin' ? c.administrator : c.customer }}</span></div>
      </header>

      <section class="account-stats" :aria-label="c.overview">
        <NuxtLinkLocale to="/orders"><span class="stat-icon"><svg viewBox="0 0 24 24" fill="none"><path d="m4 8 8-4 8 4v9l-8 4-8-4V8Zm0 0 8 4 8-4m-8 4v9" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg></span><span><strong>{{ loading ? '—' : stats.orders }}</strong><small>{{ c.orders }}</small></span><b>‹</b></NuxtLinkLocale>
        <NuxtLinkLocale to="/tickets"><span class="stat-icon"><svg viewBox="0 0 24 24" fill="none"><path d="M4 5h16v11H10l-5 4v-4H4V5Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg></span><span><strong>{{ loading ? '—' : stats.tickets }}</strong><small>{{ c.tickets }}</small></span><b>‹</b></NuxtLinkLocale>
        <NuxtLinkLocale to="/notifications"><span class="stat-icon"><svg viewBox="0 0 24 24" fill="none"><path d="M6 10a6 6 0 0 1 12 0c0 5 2 6 2 6H4s2-1 2-6Zm4 9h4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></span><span><strong>{{ loading ? '—' : stats.unread }}</strong><small>{{ c.unread }}</small></span><b>‹</b></NuxtLinkLocale>
      </section>

      <div class="account-layout">
        <aside class="account-nav">
          <p>{{ c.quick }}</p>
          <button :class="{ active: activeSection === 'profile' }" @click="showSection('profile')"><svg viewBox="0 0 20 20" fill="none"><circle cx="10" cy="6.5" r="3" stroke="currentColor" stroke-width="1.5"/><path d="M4.5 16c.6-2.7 2.7-4.1 5.5-4.1s4.9 1.4 5.5 4.1" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>{{ c.profile }}</button>
          <button :class="{ active: activeSection === 'addresses' }" @click="showSection('addresses')">⌖ {{ accountCopy.addresses }}</button>
          <button :class="{ active: activeSection === 'preferences' }" @click="showSection('preferences')">◌ {{ accountCopy.preferences }}</button>
          <button :class="{ active: activeSection === 'security' }" @click="showSection('security')"><svg viewBox="0 0 20 20" fill="none"><rect x="4.5" y="8.5" width="11" height="8" rx="2" stroke="currentColor" stroke-width="1.5"/><path d="M7 8.5V6a3 3 0 0 1 6 0v2.5" stroke="currentColor" stroke-width="1.5"/></svg>{{ c.security }}</button>
          <NuxtLinkLocale to="/orders"><svg viewBox="0 0 20 20" fill="none"><path d="m3.5 6.5 6.5-3 6.5 3v7l-6.5 3-6.5-3v-7Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>{{ c.orders }}</NuxtLinkLocale>
          <NuxtLinkLocale to="/tickets"><svg viewBox="0 0 20 20" fill="none"><path d="M4 4.5h12v8H9l-3.5 3v-3H4v-8Z" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>{{ c.tickets }}</NuxtLinkLocale>
          <NuxtLinkLocale v-if="user.role === 'admin'" to="/admin" class="admin-link"><svg viewBox="0 0 20 20" fill="none"><path d="M3.5 8 10 3l6.5 5v8h-13V8Zm4 8v-5h5v5" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>{{ c.admin }}</NuxtLinkLocale>
        </aside>

        <div class="account-content">
          <section id="account-profile" class="account-card">
            <div class="card-heading"><span><svg viewBox="0 0 20 20" fill="none"><circle cx="10" cy="6.5" r="3" stroke="currentColor" stroke-width="1.5"/><path d="M4.5 16c.6-2.7 2.7-4.1 5.5-4.1s4.9 1.4 5.5 4.1" stroke="currentColor" stroke-width="1.5"/></svg></span><div><h2>{{ c.edit }}</h2><p>{{ c.editHint }}</p></div></div>
            <form class="profile-form" @submit.prevent="saveProfile">
              <label>{{ c.first }}<input v-model="form.first_name" class="field" required autocomplete="given-name" /></label>
              <label>{{ c.last }}<input v-model="form.last_name" class="field" required autocomplete="family-name" /></label>
              <label class="wide">{{ c.email }}<span class="email-field"><input :value="user.email" class="field" disabled /><svg viewBox="0 0 20 20" fill="none"><path d="m6 10 2.5 2.5L14.5 6.5" stroke="currentColor" stroke-width="1.5"/></svg></span></label>
              <label>{{ c.phone }}<input :value="user.phone || '—'" class="field" disabled /></label>
              <label>{{ c.company }}<input v-model="form.company" class="field" autocomplete="organization" /></label>
              <label>{{ accountCopy.country }}<input v-model="form.country" class="field" maxlength="2" placeholder="IR" /></label>
              <label>{{ locale === 'fa' ? 'تاریخ تولد' : 'Birth date' }}<input v-model="form.birth_date" class="field" type="date" /></label>
              <div class="form-action wide"><button class="btn btn-primary" :disabled="saving">{{ saving ? c.saving : c.save }}</button></div>
            </form>
            <BusinessProfile />
          </section>

          <section id="account-addresses" class="account-card">
            <div class="card-heading section-heading"><div><h2>{{ accountCopy.addresses }}</h2><p>{{ locale === 'fa' ? 'نشانی‌های تحویل داخلی و بین‌المللی خود را مدیریت کنید.' : 'Manage domestic and international delivery destinations.' }}</p></div><button class="btn btn-primary compact" @click="editAddress()">+ {{ accountCopy.addAddress }}</button></div>
            <div v-if="!addresses.length" class="empty-state">⌖<p>{{ accountCopy.emptyAddress }}</p><button class="btn btn-ghost" @click="editAddress()">{{ accountCopy.addAddress }}</button></div>
            <div v-else class="address-grid"><article v-for="row in addresses" :key="row.id" class="address-item"><header><strong>{{ row.label }}</strong><span v-if="row.is_default">{{ accountCopy.default }}</span></header><p>{{ row.full_name }} · {{ row.phone }}</p><p>{{ [row.line1,row.line2,row.city,row.province,row.country,row.postal_code].filter(Boolean).join('، ') }}</p><footer><button @click="editAddress(row)">{{ accountCopy.editAddress }}</button><button v-if="!row.is_default" @click="makeDefault(row)">{{ accountCopy.setDefault }}</button><button class="danger" @click="removeAddress(row)">{{ accountCopy.delete }}</button></footer></article></div>
            <form v-if="addressOpen" class="address-form" @submit.prevent="saveAddress"><h3>{{ addressForm.id ? accountCopy.editAddress : accountCopy.addAddress }}</h3><label>{{ accountCopy.label }}<input v-model="addressForm.label" class="field" required /></label><label>{{ accountCopy.fullName }}<input v-model="addressForm.full_name" class="field" required /></label><label>{{ c.phone }}<input v-model="addressForm.phone" class="field" required inputmode="tel" /></label><label>{{ accountCopy.country }}<input v-model="addressForm.country" class="field" required /></label><label>{{ accountCopy.province }}<input v-model="addressForm.province" class="field" /></label><label>{{ accountCopy.city }}<input v-model="addressForm.city" class="field" required /></label><label>{{ accountCopy.postal }}<input v-model="addressForm.postal_code" class="field" /></label><label class="wide">{{ accountCopy.line1 }}<input v-model="addressForm.line1" class="field" required /></label><label class="wide">{{ accountCopy.line2 }}<input v-model="addressForm.line2" class="field" /></label><label class="wide">{{ accountCopy.instructions }}<textarea v-model="addressForm.delivery_instructions" class="field" rows="2" /></label><label class="check wide"><input v-model="addressForm.is_default" type="checkbox" /> {{ accountCopy.default }}</label><div class="form-buttons wide"><button type="button" class="btn btn-ghost" @click="addressOpen=false">{{ accountCopy.cancel }}</button><button class="btn btn-primary">{{ c.save }}</button></div></form>
          </section>

          <section id="account-preferences" class="account-card">
            <div class="card-heading"><div><h2>{{ accountCopy.preferences }}</h2><p>{{ locale === 'fa' ? 'زبان و نوع پیام‌هایی را که دریافت می‌کنید کنترل کنید.' : 'Control your language and the messages you receive.' }}</p></div></div>
            <form v-if="emailPreferences.eligible" class="email-language-card" @submit.prevent="saveEmailLanguage"><span class="email-language-icon" aria-hidden="true">✉</span><div><h3>{{ t('account.emailPreferences.title') }}</h3><p>{{ t('account.emailPreferences.description') }}</p></div><label><span>{{ t('account.emailPreferences.label') }}</span><select v-model="emailPreferences.email_language" class="field"><option value="auto">{{ t('account.emailPreferences.auto') }}</option><option value="fa">فارسی</option><option value="en">English</option></select></label><button class="btn btn-primary" :disabled="savingEmailLanguage">{{ savingEmailLanguage ? t('account.emailPreferences.saving') : accountCopy.savePrefs }}</button></form>
            <form class="preference-form" @submit.prevent="savePreferences"><label class="language-row">{{ accountCopy.language }}<select v-model="preferences.interface_locale" class="field"><option value="fa">فارسی</option><option value="en">English</option></select></label><div class="toggle-list"><label><span><strong>{{ accountCopy.transactional }}</strong></span><input v-model="preferences.email_transactional" type="checkbox" /></label><label><span><strong>{{ accountCopy.inApp }}</strong></span><input v-model="preferences.in_app_transactional" type="checkbox" /></label><label><span><strong>{{ accountCopy.marketing }}</strong></span><input v-model="preferences.marketing_email" type="checkbox" /></label><label><span><strong>{{ accountCopy.newsletter }}</strong></span><input v-model="preferences.newsletter" type="checkbox" /></label><label><span><strong>{{ accountCopy.recommendations }}</strong></span><input v-model="preferences.product_recommendations" type="checkbox" /></label><label><span><strong>{{ accountCopy.reminders }}</strong></span><input v-model="preferences.cart_reminders" type="checkbox" /></label></div><button class="btn btn-primary">{{ accountCopy.savePrefs }}</button></form>
          </section>

          <section id="account-security" class="account-card">
            <div class="card-heading"><span><svg viewBox="0 0 20 20" fill="none"><rect x="4.5" y="8.5" width="11" height="8" rx="2" stroke="currentColor" stroke-width="1.5"/><path d="M7 8.5V6a3 3 0 0 1 6 0v2.5" stroke="currentColor" stroke-width="1.5"/></svg></span><div><h2>{{ c.security }}</h2><p>{{ c.securityHint }}</p></div></div>
            <div class="security-methods"><div><span class="method-logo">•••</span><p><strong>{{ c.password }}</strong><small>{{ user.has_password ? c.connected : c.notSet }}</small></p><i :class="{ on: user.has_password }" /></div><div><span class="google-logo">G</span><p><strong>{{ c.google }}</strong><small>{{ user.has_google ? c.linked : c.notLinked }}</small></p><i :class="{ on: user.has_google }" /></div></div>
            <form class="phone-link-form" @submit.prevent="phoneFlow.step === 'phone' ? sendPhoneCode() : confirmPhoneCode()"><div><h3>{{ locale === 'fa' ? (user.phone ? 'تغییر شماره موبایل' : 'افزودن شماره موبایل') : (user.phone ? 'Change mobile number' : 'Add mobile number') }}</h3><p v-if="user.phone">{{ user.phone }} · {{ user.is_phone_verified ? c.verified : c.notSet }}</p></div><label v-if="phoneFlow.step === 'phone'">{{ c.phone }}<input v-model="phoneFlow.phone" class="field" inputmode="tel" placeholder="09123456789" required /></label><label v-else>{{ locale === 'fa' ? 'کد پیامکی' : 'SMS code' }}<input v-model="phoneFlow.code" class="field otp-field" inputmode="numeric" maxlength="6" required /></label><div v-if="phoneFlow.development_code" class="dev-phone-code">Development: <strong>{{ phoneFlow.development_code }}</strong></div><button class="btn btn-ghost">{{ phoneFlow.step === 'phone' ? (locale === 'fa' ? 'ارسال کد تأیید' : 'Send verification code') : (locale === 'fa' ? 'تأیید شماره' : 'Verify number') }}</button></form>
            <form class="password-form" @submit.prevent="changePassword">
              <h3>{{ needsPassword ? c.setPassword : c.changePassword }}</h3><p>{{ c.passwordHint }}</p>
              <AppPasswordField v-if="!needsPassword" v-model="pw.current_password" :label="c.currentPassword" autocomplete="current-password" :minlength="undefined" />
              <AppPasswordField v-model="pw.new_password" :label="c.newPassword" autocomplete="new-password" :minlength="8" />
              <AppPasswordField v-if="needsPassword" v-model="pw.confirm" :label="c.confirmPassword" autocomplete="new-password" :minlength="8" />
              <button class="btn btn-ghost" :disabled="changingPassword">{{ needsPassword ? c.setPassword : c.changePassword }}</button>
            </form>
            <div class="session-block"><h3>{{ accountCopy.sessions }}</h3><article v-for="row in sessions" :key="row.id"><div><strong>{{ row.user_agent || 'Unknown device' }}</strong><small>{{ row.ip_address || '—' }} · {{ new Date(row.created_at).toLocaleDateString(locale) }}</small></div><span>{{ accountCopy.active }}</span><button @click="revokeSession(row)">{{ accountCopy.revoke }}</button></article></div>
          </section>
          <button class="logout-button" @click="logout">{{ accountCopy.signOut }}</button>
          <p v-if="message" class="account-message success" role="status">{{ message }}</p><p v-if="error" class="account-message error" role="alert">{{ error }}</p>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.email-language-card{display:grid;grid-template-columns:auto 1fr minmax(10rem,13rem) auto;align-items:end;gap:1rem;margin-top:1rem;padding:1rem;border:1px solid color-mix(in srgb,var(--gold) 32%,var(--line));border-radius:1rem;background:color-mix(in srgb,var(--gold) 6%,var(--bg))}.email-language-icon{width:2.5rem;height:2.5rem;display:grid;place-items:center;align-self:start;border-radius:.8rem;background:color-mix(in srgb,var(--gold) 15%,var(--surface));color:var(--gold);font-size:1.15rem}.email-language-card h3{font-size:.84rem}.email-language-card p{margin-top:.3rem;color:var(--muted);font-size:.68rem;line-height:1.7}.email-language-card label{display:grid;gap:.35rem;color:var(--muted);font-size:.66rem;font-weight:700}@media(max-width:780px){.email-language-card{grid-template-columns:auto 1fr}.email-language-card label,.email-language-card button{grid-column:1/-1}.email-language-card button{width:100%}}
.phone-link-form{display:grid;grid-template-columns:1fr minmax(12rem,1fr) auto;align-items:end;gap:.8rem;margin-top:1rem;padding:1rem;border:1px solid var(--line);border-radius:1rem}.phone-link-form h3{font-size:.82rem}.phone-link-form p{margin-top:.25rem;color:var(--muted);font-size:.65rem;direction:ltr;text-align:start}.phone-link-form label{display:grid;gap:.35rem;color:var(--muted);font-size:.66rem}.otp-field{direction:ltr;text-align:center;letter-spacing:.3em}.dev-phone-code{grid-column:2/-1;color:var(--gold);font-size:.64rem}.dev-phone-code strong{direction:ltr;letter-spacing:.15em}@media(max-width:680px){.phone-link-form{grid-template-columns:1fr;align-items:stretch}.dev-phone-code{grid-column:auto}}
.account-page{min-height:70vh;background:radial-gradient(circle at 85% 0,color-mix(in srgb,var(--gold) 9%,transparent),transparent 28%)}.account-shell{padding-block:3rem 5rem}.account-hero{display:flex;align-items:flex-end;justify-content:space-between;gap:1.5rem;padding:1.8rem;border:1px solid var(--line);border-radius:1.75rem;background:linear-gradient(125deg,color-mix(in srgb,var(--surface) 96%,var(--gold)),var(--surface));box-shadow:0 24px 70px -50px rgba(30,20,12,.65)}.account-identity{display:flex;align-items:center;gap:1.1rem}.account-avatar{width:4.25rem;height:4.25rem;display:grid;place-items:center;flex:none;border:3px solid color-mix(in srgb,var(--gold) 40%,white);border-radius:1.35rem;background:linear-gradient(145deg,var(--accent),color-mix(in srgb,var(--accent) 60%,#17100c));color:white;font-size:1.45rem;font-weight:850}.section-kicker{color:var(--gold);font-size:.7rem;font-weight:800;letter-spacing:.08em}.account-identity h1{margin-top:.25rem;font-family:var(--font-display);font-size:clamp(1.5rem,4vw,2.35rem);line-height:1.2}.account-email{margin-top:.3rem;color:var(--muted);font-size:.8rem;direction:ltr;text-align:start}.account-badges{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:.5rem}.account-badges span{display:flex;align-items:center;gap:.35rem;padding:.45rem .7rem;border:1px solid var(--line);border-radius:999px;background:var(--bg);color:var(--muted);font-size:.68rem;font-weight:700}.account-badges svg{width:.95rem;color:var(--success)}.account-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:.8rem;margin-top:1rem}.account-stats a{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:.8rem;padding:1rem;border:1px solid var(--line);border-radius:1.15rem;background:var(--surface);transition:.2s}.account-stats a:hover{transform:translateY(-2px);border-color:color-mix(in srgb,var(--gold) 48%,var(--line));box-shadow:0 15px 35px -28px rgba(30,20,12,.7)}.stat-icon,.card-heading>span{width:2.45rem;height:2.45rem;display:grid;place-items:center;border-radius:.8rem;background:color-mix(in srgb,var(--gold) 12%,var(--surface));color:var(--gold)}.stat-icon svg,.card-heading>span svg{width:1.25rem}.account-stats a>span:nth-child(2){display:flex;flex-direction:column}.account-stats strong{font-size:1.15rem}.account-stats small{color:var(--muted);font-size:.67rem}.account-stats b{color:var(--muted);font-size:1.25rem}.account-layout{display:grid;grid-template-columns:14rem minmax(0,1fr);align-items:start;gap:1.25rem;margin-top:1.25rem}.account-nav{position:sticky;top:6.5rem;display:grid;padding:.7rem;border:1px solid var(--line);border-radius:1.25rem;background:var(--surface)}.account-nav>p{padding:.55rem .65rem;color:var(--muted);font-size:.65rem;font-weight:800}.account-nav a,.account-nav button{display:flex;align-items:center;gap:.65rem;min-height:2.85rem;padding:.65rem .7rem;border-radius:.8rem;color:var(--muted);font-size:.76rem;font-weight:700;text-align:start;transition:.16s}.account-nav svg{width:1.1rem;flex:none}.account-nav a:hover,.account-nav button:hover,.account-nav button.active{background:var(--bg-soft);color:var(--text)}.account-nav button.active{box-shadow:inset 3px 0 var(--gold)}[dir=rtl] .account-nav button.active{box-shadow:inset -3px 0 var(--gold)}.account-nav .admin-link{margin-top:.5rem;background:linear-gradient(135deg,var(--accent),color-mix(in srgb,var(--accent) 72%,#17100c));color:white}.account-content{display:grid;gap:1rem}.account-card{scroll-margin-top:7rem;padding:1.4rem;border:1px solid var(--line);border-radius:1.4rem;background:var(--surface)}.card-heading{display:flex;gap:.8rem;padding-bottom:1.2rem;border-bottom:1px solid var(--line)}.card-heading h2{font-size:1rem;font-weight:850}.card-heading p{margin-top:.25rem;color:var(--muted);font-size:.72rem}.profile-form{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin-top:1.25rem}.profile-form label{display:grid;gap:.45rem;color:var(--muted);font-size:.72rem;font-weight:700}.profile-form .wide{grid-column:1/-1}.field{background:var(--bg);color:var(--text)}.email-field{position:relative}.email-field .field{width:100%;padding-inline-end:2.5rem;opacity:.72}.email-field svg{position:absolute;top:50%;inset-inline-end:.8rem;width:1rem;transform:translateY(-50%);color:var(--success)}.form-action{display:flex;justify-content:flex-end;padding-top:.25rem}.form-action .btn{min-width:10rem}.security-methods{display:grid;grid-template-columns:1fr 1fr;gap:.75rem;margin-top:1.1rem}.security-methods>div{display:grid;grid-template-columns:auto 1fr auto;align-items:center;gap:.7rem;padding:.85rem;border:1px solid var(--line);border-radius:1rem;background:var(--bg)}.method-logo,.google-logo{width:2rem;height:2rem;display:grid;place-items:center;border-radius:.65rem;background:var(--surface);font-weight:900}.google-logo{color:#4285f4}.security-methods p{display:flex;flex-direction:column}.security-methods strong{font-size:.75rem}.security-methods small{color:var(--muted);font-size:.64rem}.security-methods i{width:.5rem;height:.5rem;border-radius:50%;background:#aaa}.security-methods i.on{background:#23845b;box-shadow:0 0 0 4px color-mix(in srgb,#23845b 12%,transparent)}.password-form{display:grid;gap:.9rem;margin-top:1rem;padding:1rem;border-radius:1rem;background:var(--bg-soft)}.password-form h3{font-size:.85rem;font-weight:800}.password-form>p{margin-top:-.55rem;color:var(--muted);font-size:.68rem}.password-form .btn{justify-self:start}.account-message{padding:.8rem 1rem;border-radius:.8rem;font-size:.75rem;font-weight:700}.account-message.success{background:color-mix(in srgb,#23845b 10%,transparent);color:var(--success)}.account-message.error{background:color-mix(in srgb,#b42318 10%,transparent);color:var(--danger)}
.section-heading{align-items:center;justify-content:space-between}.btn.compact{min-height:2.4rem;padding:.55rem .85rem;font-size:.7rem}.empty-state{display:grid;place-items:center;gap:.7rem;padding:2.5rem;color:var(--muted);text-align:center}.address-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.75rem;margin-top:1rem}.address-item{padding:1rem;border:1px solid var(--line);border-radius:1rem;background:var(--bg)}.address-item header{display:flex;align-items:center;justify-content:space-between;gap:.5rem}.address-item header span{padding:.25rem .5rem;border-radius:999px;background:color-mix(in srgb,#23845b 12%,transparent);color:var(--success);font-size:.58rem}.address-item p{margin-top:.55rem;color:var(--muted);font-size:.68rem;line-height:1.7}.address-item footer{display:flex;flex-wrap:wrap;gap:.75rem;margin-top:.85rem;padding-top:.7rem;border-top:1px solid var(--line)}.address-item footer button{color:var(--gold);font-size:.63rem;font-weight:800}.address-item footer .danger{color:var(--danger)}.address-form{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.85rem;margin-top:1rem;padding:1rem;border-radius:1rem;background:var(--bg-soft)}.address-form h3,.address-form .wide{grid-column:1/-1}.address-form label{display:grid;gap:.4rem;color:var(--muted);font-size:.68rem;font-weight:700}.address-form .check{display:flex;align-items:center}.form-buttons{display:flex;justify-content:flex-end;gap:.6rem}.preference-form{display:grid;gap:1rem;margin-top:1rem}.language-row{display:grid;grid-template-columns:1fr minmax(8rem,14rem);align-items:center;gap:1rem;font-size:.75rem;font-weight:800}.toggle-list{display:grid;grid-template-columns:1fr 1fr;gap:.6rem}.toggle-list label{display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:.8rem;border:1px solid var(--line);border-radius:.85rem;background:var(--bg);font-size:.68rem}.preference-form>.btn{justify-self:start}.session-block{display:grid;gap:.55rem;margin-top:1rem}.session-block h3{margin-bottom:.2rem;font-size:.85rem}.session-block article{display:grid;grid-template-columns:1fr auto auto;align-items:center;gap:.8rem;padding:.75rem;border:1px solid var(--line);border-radius:.85rem}.session-block article div{display:grid}.session-block small{color:var(--muted);font-size:.58rem;direction:ltr;text-align:start}.session-block span{color:var(--success);font-size:.6rem}.session-block button{color:var(--danger);font-size:.62rem;font-weight:800}.logout-button{justify-self:start;padding:.7rem 1rem;border:1px solid color-mix(in srgb,#b42318 30%,var(--line));border-radius:.8rem;color:var(--danger);font-size:.72rem;font-weight:800}
@media(max-width:900px){.account-layout{grid-template-columns:1fr}.account-nav{position:static;display:flex;overflow:auto}.account-nav>p{display:none}.account-nav a,.account-nav button{white-space:nowrap}.account-nav .admin-link{margin-top:0}.account-nav button.active{box-shadow:inset 0 -3px var(--gold)}}
@media(max-width:680px){.account-shell{padding-block:1.25rem 3rem}.account-hero{align-items:flex-start;padding:1.1rem;border-radius:1.25rem}.account-avatar{width:3.25rem;height:3.25rem;border-radius:1rem}.account-badges{display:none}.account-stats{grid-template-columns:1fr}.account-stats a{padding:.8rem}.account-card{padding:1rem;border-radius:1.15rem}.profile-form,.security-methods,.address-grid,.address-form,.toggle-list{grid-template-columns:1fr}.profile-form .wide,.address-form h3,.address-form .wide{grid-column:auto}.form-action{justify-content:stretch}.form-action .btn{width:100%}.account-nav{margin-inline:-.25rem;padding:.45rem}.account-nav a,.account-nav button{min-height:2.55rem}.card-heading p{line-height:1.7}.section-heading{align-items:flex-start}.language-row{grid-template-columns:1fr}.session-block article{grid-template-columns:1fr auto}.session-block article button{grid-column:1/-1;justify-self:start}.form-buttons .btn{flex:1}}
</style>
