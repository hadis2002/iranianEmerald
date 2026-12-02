<script setup lang="ts">
definePageMeta({ layout: "auth" })
const { locale } = useI18n()
const { afterAuthHome } = useLoginRedirect()
const { user, loadMe, loginWithGoogle, requestOtp, verifyOtp, completeOtpProfile } = useAuth()
const route = useRoute()
const text = {
  fa: { title: "ورود یا ساخت حساب", intro: "با موبایل، ایمیل یا حساب گوگل ادامه دهید؛ حساب قبلی شما خودکار تشخیص داده می‌شود.", email: "ایمیل", mobile: "شماره موبایل", send: "ارسال کد یک‌بارمصرف", resend: "ارسال مجدد کد", google: "ادامه با گوگل", or: "یا با کد یک‌بارمصرف", code: "کد ۶ رقمی", verify: "تأیید و ادامه", sent: "کد برای {email} ارسال شد.", change: "تغییر شماره یا ایمیل", newTitle: "این مشخصات هنوز حسابی ندارد", newHint: "اکنون حساب تازه بسازید؛ بعداً می‌توانید روش‌های ورود دیگر را از بخش امنیت متصل کنید.", first: "نام (اختیاری)", last: "نام خانوادگی (اختیاری)", finish: "تکمیل ساخت حساب", phone: "ورود با موبایل", dev: "کد آزمایشی توسعه", devHint: "ارائه‌دهندهٔ Development فعال است؛ این کد در Production هرگز نمایش داده نمی‌شود.", secure: "کد پیامکی ۲ دقیقه و کد ایمیل ۱۰ دقیقه اعتبار دارد؛ پس از ۵ تلاش ناموفق قفل می‌شود.", back: "بازگشت", error: "انجام عملیات ممکن نشد. دوباره تلاش کنید." },
  en: { title: "Sign in or create an account", intro: "Continue with email or Google. Existing customers are signed into the same account automatically.", email: "Email address", send: "Send one-time code", google: "Continue with Google", or: "or use email", code: "6-digit code", verify: "Verify and continue", sent: "We sent a code to {email}.", change: "Change email", newTitle: "This email is new", newHint: "Create a new account now. You can securely connect it to an older account later from Security.", first: "First name (optional)", last: "Last name (optional)", finish: "Finish account setup", phone: "Continue with mobile", unavailable: "Available after an SMS provider is connected", dev: "Development code", devHint: "Local email delivery is not configured. This code is shown for development only.", secure: "The code expires in 10 minutes and locks after 5 failed attempts.", back: "Back", error: "We could not complete that request. Please try again." },
}
const c = computed(() => text[locale.value as "fa" | "en"] || text.en)
const step = ref<"identify" | "code" | "new">("identify")
const channel = ref<"phone" | "email">("phone")
const email = ref(""), phone = ref(""), code = ref(""), challengeId = ref(""), registrationToken = ref(""), pendingToken = ref("")
const destination = computed(() => channel.value === "phone" ? phone.value : email.value)
const firstName = ref(""), lastName = ref(""), developmentCode = ref(""), error = ref("")
const loading = ref(false)
const oauthError = computed(() => route.query.error ? String(route.query.error).replaceAll("_", " ") : "")
onMounted(async () => { await loadMe(); if (user.value) await navigateTo(afterAuthHome(user.value.role), { replace: true }) })
function message(value: string) { return value.replace("{email}", destination.value) }
function reset() { step.value = "identify"; code.value = ""; challengeId.value = ""; developmentCode.value = ""; error.value = "" }
async function sendCode() {
  loading.value = true; error.value = ""
  try { const data = await requestOtp(destination.value.trim(), channel.value); challengeId.value = data.challenge_id; developmentCode.value = data.development_code || ""; step.value = "code"; await nextTick(); document.querySelector<HTMLInputElement>("#otp-code")?.focus() }
  catch (err: any) { error.value = err?.message || c.value.error } finally { loading.value = false }
}
async function confirmCode() {
  loading.value = true; error.value = ""
  try {
    const data = await verifyOtp(challengeId.value, code.value)
    if (data.status === "authenticated") return await navigateTo(afterAuthHome(data.tokens.user.role))
    registrationToken.value = data.registration_token; pendingToken.value = data.pending_token
    if (import.meta.client) sessionStorage.setItem("pending-identity-token", pendingToken.value)
    step.value = "new"
  } catch (err: any) { error.value = err?.message || c.value.error } finally { loading.value = false }
}
async function createAccount() {
  loading.value = true; error.value = ""
  try { const data = await completeOtpProfile(registrationToken.value, { first_name: firstName.value, last_name: lastName.value, locale: locale.value }); if (import.meta.client) sessionStorage.removeItem("pending-identity-token"); await navigateTo(afterAuthHome(data.user.role)) }
  catch (err: any) { error.value = err?.message || c.value.error } finally { loading.value = false }
}
</script>
<template>
  <div class="auth-page unified-auth"><div class="auth-page__wrap container-page">
    <article class="auth-panel identity-card" aria-labelledby="identity-title">
      <AuthBrandHeader :title="c.title" heading-id="identity-title" /><p class="identity-intro">{{ c.intro }}</p>
      <div v-if="oauthError" class="auth-alert auth-alert--error" role="alert">{{ oauthError }}</div><div v-if="error" class="auth-alert auth-alert--error" role="alert">{{ error }}</div>
      <div v-if="step === 'identify'" class="identity-body">
        <AuthGoogleButton :loading="loading" :label="c.google" :loading-label="c.google" @click="loginWithGoogle(locale)" /><AuthOrDivider :label="c.or" />
        <div class="channel-tabs"><button :class="{active:channel==='phone'}" @click="channel='phone'">{{ c.mobile || c.phone }}</button><button :class="{active:channel==='email'}" @click="channel='email'">{{ c.email }}</button></div>
        <form class="auth-form" @submit.prevent="sendCode"><label v-if="channel==='phone'" class="auth-field"><span class="auth-label">{{ c.mobile || c.phone }}</span><input v-model="phone" class="field ltr" type="tel" inputmode="tel" autocomplete="tel" required autofocus placeholder="09123456789" pattern="(?:\+98|0098|98|0)?9[0-9]{9}" /></label><label v-else class="auth-field"><span class="auth-label">{{ c.email }}</span><input v-model="email" class="field ltr" type="email" autocomplete="email" required autofocus placeholder="name@example.com" /></label><button class="btn btn-primary auth-submit" :disabled="loading">{{ loading ? '…' : c.send }}</button></form>
      </div>
      <div v-else-if="step === 'code'" class="identity-body">
        <p class="code-sent">{{ message(c.sent) }} <button type="button" @click="reset">{{ c.change }}</button></p>
        <div v-if="developmentCode" class="development-code"><span>{{ c.dev }}</span><strong>{{ developmentCode }}</strong><small>{{ c.devHint }}</small></div>
        <form class="auth-form" @submit.prevent="confirmCode"><label class="auth-field"><span class="auth-label">{{ c.code }}</span><input id="otp-code" v-model="code" class="field otp-input" inputmode="numeric" autocomplete="one-time-code" pattern="[0-9]{6}" maxlength="6" required /></label><small class="security-note">{{ c.secure }}</small><button class="btn btn-primary auth-submit" :disabled="loading || code.length !== 6">{{ loading ? '…' : c.verify }}</button><button class="text-action" type="button" @click="sendCode">{{ c.resend || c.send }}</button></form>
      </div>
      <div v-else class="identity-body new-account">
        <div class="new-mark">✓</div><h2>{{ c.newTitle }}</h2><p>{{ c.newHint }}</p>
        <form class="auth-form two-fields" @submit.prevent="createAccount"><label class="auth-field"><span class="auth-label">{{ c.first }}</span><input v-model="firstName" class="field" autocomplete="given-name" /></label><label class="auth-field"><span class="auth-label">{{ c.last }}</span><input v-model="lastName" class="field" autocomplete="family-name" /></label><button class="btn btn-primary auth-submit wide" :disabled="loading">{{ loading ? '…' : c.finish }}</button></form><button class="text-action" type="button" @click="reset">{{ c.back }}</button>
      </div>
    </article>
  </div></div>
</template>
<style scoped>
.channel-tabs{display:grid;grid-template-columns:1fr 1fr;padding:.25rem;border-radius:.9rem;background:var(--bg-soft)}.channel-tabs button{padding:.65rem;border-radius:.7rem;color:var(--muted);font-size:.72rem;font-weight:800}.channel-tabs button.active{background:var(--surface);color:var(--text);box-shadow:0 6px 20px -15px rgba(0,0,0,.7)}
.identity-card{width:min(100%,34rem)}.identity-intro{max-width:28rem;margin:-.35rem auto 1.4rem;color:var(--muted);font-size:.76rem;line-height:1.9;text-align:center}.identity-body{display:grid;gap:1rem}.ltr{direction:ltr;text-align:left}.phone-option{display:grid;grid-template-columns:2.5rem 1fr;gap:.1rem .75rem;align-items:center;width:100%;padding:.75rem;border:1px dashed var(--line);border-radius:1rem;color:var(--muted);text-align:start;opacity:.72}.phone-option span{grid-row:1/3;display:grid;place-items:center;width:2.5rem;height:2.5rem;border-radius:.75rem;background:var(--bg-soft)}.phone-option strong{font-size:.75rem}.phone-option small{font-size:.62rem}.code-sent{color:var(--muted);font-size:.75rem;text-align:center}.code-sent button,.text-action{color:var(--gold);font-weight:800}.development-code{display:grid;grid-template-columns:1fr auto;gap:.25rem 1rem;padding:.85rem 1rem;border:1px solid color-mix(in srgb,#d49a32 45%,var(--line));border-radius:1rem;background:color-mix(in srgb,#d49a32 8%,var(--surface))}.development-code span{font-size:.68rem;font-weight:800}.development-code strong{direction:ltr;font-size:1.1rem;letter-spacing:.18em}.development-code small{grid-column:1/-1;color:var(--muted);font-size:.62rem;line-height:1.7}.otp-input{direction:ltr;text-align:center;font-size:1.35rem;font-weight:850;letter-spacing:.5em}.security-note{color:var(--muted);font-size:.62rem;line-height:1.7}.text-action{justify-self:center;padding:.3rem;font-size:.7rem}.new-account{text-align:center}.new-mark{display:grid;place-items:center;width:3rem;height:3rem;margin:auto;border-radius:1rem;background:color-mix(in srgb,#26845d 12%,var(--surface));color:#26845d;font-size:1.25rem}.new-account h2{font-size:1rem}.new-account>p{color:var(--muted);font-size:.72rem;line-height:1.8}.two-fields{grid-template-columns:1fr 1fr;text-align:start}.two-fields .wide{grid-column:1/-1}@media(max-width:520px){.identity-card{border:0;box-shadow:none}.two-fields{grid-template-columns:1fr}.two-fields .wide{grid-column:auto}.unified-auth .auth-page__wrap{padding-inline:.75rem}.otp-input{letter-spacing:.35em}}
</style>
