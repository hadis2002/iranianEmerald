<script setup lang="ts">
definePageMeta({ layout: "auth" })
const { locale } = useI18n()
const { afterAuthHome } = useLoginRedirect()
const { authError } = useAuthErrors()
const { user, loadMe, loginWithGoogle, requestOtp, verifyOtp, completeOtpProfile } = useAuth()
const route = useRoute()
const router = useRouter()

const copy = {
  fa: { eyebrow:"Iranian Emerald",title:"خوش آمدید",intro:"برای ورود یا ساخت حساب، یکی از روش‌ها را انتخاب کنید.",email:"ایمیل",mobile:"شماره موبایل",phonePlaceholder:"0912 345 6789",emailPlaceholder:"name@example.com",send:"دریافت کد تأیید",google:"ادامه با Google",divider:"یا",codeTitle:"کد تأیید را وارد کنید",codeHint:"کد ۶ رقمی ارسال‌شده به",edit:"ویرایش",verify:"تأیید و ادامه",resend:"ارسال دوباره",resendIn:"ارسال دوباره تا {seconds} ثانیه",dev:"کد محیط توسعه",newTitle:"تکمیل حساب",newHint:"برای شخصی‌سازی تجربه خرید، نام خود را وارد کنید.",first:"نام",last:"نام خانوادگی",finish:"ساخت حساب و ورود",back:"بازگشت" },
  en: { eyebrow:"Iranian Emerald",title:"Welcome",intro:"Choose a secure way to sign in or create your account.",email:"Email",mobile:"Mobile",phonePlaceholder:"0912 345 6789",emailPlaceholder:"name@example.com",send:"Send verification code",google:"Continue with Google",divider:"or",codeTitle:"Enter verification code",codeHint:"Enter the 6-digit code sent to",edit:"Edit",verify:"Verify and continue",resend:"Send again",resendIn:"Send again in {seconds}s",dev:"Development code",newTitle:"Complete your account",newHint:"Add your name to personalize your shopping experience.",first:"First name",last:"Last name",finish:"Create account and continue",back:"Back" },
}
const c = computed(() => copy[locale.value as "fa"|"en"] || copy.en)
const step = ref<"identify"|"code"|"new">("identify")
const channel = ref<"phone"|"email">("phone")
const email=ref(""), phone=ref(""), challengeId=ref(""), registrationToken=ref(""), pendingToken=ref("")
type ErrorScope = "google"|"phone"|"email"|"otp"|"profile"
const firstName=ref(""), lastName=ref(""), developmentCode=ref("")
const errors=reactive<Record<ErrorScope,string>>({google:"",phone:"",email:"",otp:"",profile:""})
const digits=ref(["","","","","",""]), otpInputs=ref<HTMLInputElement[]>([])
const loading=ref(false), resendRemaining=ref(0)
let resendTimer: ReturnType<typeof setInterval>|undefined
let attemptEpoch=0
const destination=computed(()=>channel.value==="phone"?phone.value.trim():email.value.trim())
const otpCode=computed(()=>digits.value.join(""))
const activeError=computed(()=>step.value==="code"?errors.otp:step.value==="new"?errors.profile:errors[channel.value])
const resendLabel=computed(()=>resendRemaining.value>0?c.value.resendIn.replace("{seconds}",String(resendRemaining.value)):c.value.resend)

onMounted(async()=>{
  const consumed=route.query.error
  if(consumed){errors.google=authError({code:String(Array.isArray(consumed)?consumed[0]:consumed)},"google");const query={...route.query};delete query.error;await router.replace({query})}
  await loadMe(); if(user.value) await navigateTo(afterAuthHome(user.value.role),{replace:true})
})
onBeforeUnmount(()=>{ if(resendTimer) clearInterval(resendTimer) })
watch(channel,()=>{invalidateAttempt();errors.phone="";errors.email="";errors.google=""})
watch(phone,()=>{invalidateAttempt();errors.phone=""})
watch(email,()=>{invalidateAttempt();errors.email=""})
watch(digits,()=>{errors.otp=""},{deep:true})
watch([firstName,lastName],()=>{errors.profile=""})
function normalizeDigits(value:string){ return value.replace(/[۰-۹]/g,ch=>String("۰۱۲۳۴۵۶۷۸۹".indexOf(ch))).replace(/[٠-٩]/g,ch=>String("٠١٢٣٤٥٦٧٨٩".indexOf(ch))).replace(/\D/g,"") }
function invalidateAttempt(){attemptEpoch++;loading.value=false}
function startResend(seconds:number){ resendRemaining.value=Math.max(0,seconds); if(resendTimer) clearInterval(resendTimer); resendTimer=setInterval(()=>{resendRemaining.value=Math.max(0,resendRemaining.value-1);if(!resendRemaining.value&&resendTimer)clearInterval(resendTimer)},1000) }
function clearErrors(...scopes:ErrorScope[]){for(const scope of scopes)errors[scope]=""}
function reset(){invalidateAttempt();step.value="identify";digits.value=["","","","","",""];challengeId.value="";developmentCode.value="";clearErrors("otp","profile");resendRemaining.value=0}
function startGoogle(){invalidateAttempt();clearErrors("google","phone","email","otp","profile");loginWithGoogle(locale.value)}
function focusOtp(index:number){nextTick(()=>otpInputs.value[index]?.focus())}
function applyOtp(value:string,start=0){const clean=normalizeDigits(value).slice(0,6-start);clean.split("").forEach((digit,offset)=>digits.value[start+offset]=digit);focusOtp(Math.min(5,start+clean.length))}
function setOtpInput(index:number,event:Event){const value=normalizeDigits((event.target as HTMLInputElement).value);if(value.length>1)return applyOtp(value,index);digits.value[index]=value.slice(-1);if(digits.value[index]&&index<5)focusOtp(index+1)}
function pasteOtp(event:ClipboardEvent){event.preventDefault();applyOtp(event.clipboardData?.getData("text")||"")}
function otpKey(index:number,event:KeyboardEvent){if(event.key==="Backspace"&&!digits.value[index]&&index>0){digits.value[index-1]="";focusOtp(index-1)}}
async function sendCode(){if(loading.value||!destination.value||resendRemaining.value>0)return;const requestChannel=channel.value;const scope:ErrorScope=step.value==="code"?"otp":requestChannel;const epoch=++attemptEpoch;loading.value=true;clearErrors(scope,"google");try{const data=await requestOtp(destination.value,requestChannel,"sign_in",locale.value);if(epoch!==attemptEpoch||requestChannel!==channel.value)return;challengeId.value=data.challenge_id;developmentCode.value=data.development_code||"";digits.value=["","","","","",""];step.value="code";startResend(data.resend_after||60);focusOtp(0)}catch(err:any){if(epoch===attemptEpoch&&(step.value==="code"||requestChannel===channel.value)){errors[scope]=authError(err,"login");if(err?.code==="rate_limited"&&err?.details?.retry_after)startResend(Number(err.details.retry_after))}}finally{if(epoch===attemptEpoch)loading.value=false}}
async function confirmCode(){if(loading.value||otpCode.value.length!==6)return;const epoch=++attemptEpoch;loading.value=true;clearErrors("otp");try{const data=await verifyOtp(challengeId.value,otpCode.value);if(epoch!==attemptEpoch||step.value!=="code")return;if(data.status==="authenticated")return await navigateTo(afterAuthHome(data.tokens.user.role));registrationToken.value=data.registration_token;pendingToken.value=data.pending_token;if(import.meta.client)sessionStorage.setItem("pending-identity-token",pendingToken.value);step.value="new"}catch(err:any){if(epoch===attemptEpoch&&step.value==="code")errors.otp=authError(err,"login")}finally{if(epoch===attemptEpoch)loading.value=false}}
async function createAccount(){if(loading.value)return;const epoch=++attemptEpoch;loading.value=true;clearErrors("profile");try{const data=await completeOtpProfile(registrationToken.value,{first_name:firstName.value,last_name:lastName.value,locale:locale.value});if(epoch!==attemptEpoch||step.value!=="new")return;if(import.meta.client)sessionStorage.removeItem("pending-identity-token");await navigateTo(afterAuthHome(data.user.role))}catch(err:any){if(epoch===attemptEpoch&&step.value==="new")errors.profile=authError(err,"register")}finally{if(epoch===attemptEpoch)loading.value=false}}
</script>

<template>
  <main class="auth-page login-shell"><article class="login-card" aria-labelledby="login-title">
    <header class="login-heading"><span>{{c.eyebrow}}</span><h1 id="login-title">{{step==='code'?c.codeTitle:step==='new'?c.newTitle:c.title}}</h1><p v-if="step==='identify'">{{c.intro}}</p><p v-else-if="step==='new'">{{c.newHint}}</p></header>
    <section v-if="step==='identify'" class="login-flow">
      <AuthGoogleButton :loading="loading" :label="c.google" :loading-label="c.google" @click="startGoogle"/><div class="error-slot" aria-live="polite"><div v-if="errors.google" class="auth-alert auth-alert--error" role="alert">{{errors.google}}</div></div><AuthOrDivider :label="c.divider"/>
      <div class="channel-tabs" role="tablist"><button type="button" role="tab" :aria-selected="channel==='phone'" :class="{active:channel==='phone'}" @click="channel='phone'">{{c.mobile}}</button><button type="button" role="tab" :aria-selected="channel==='email'" :class="{active:channel==='email'}" @click="channel='email'">{{c.email}}</button></div>
      <form class="auth-form compact-form" @submit.prevent="sendCode"><label class="auth-field"><span class="auth-label">{{channel==='phone'?c.mobile:c.email}}</span><input v-if="channel==='phone'" v-model="phone" name="phone" class="field ltr" type="tel" inputmode="tel" autocomplete="tel" required :placeholder="c.phonePlaceholder" :aria-invalid="Boolean(activeError)" aria-describedby="method-error"/><input v-else v-model="email" name="email" class="field ltr" type="email" autocomplete="email" required :placeholder="c.emailPlaceholder" :aria-invalid="Boolean(activeError)" aria-describedby="method-error"/></label><div id="method-error" class="error-slot" aria-live="polite"><div v-if="activeError" class="auth-alert auth-alert--error" role="alert">{{activeError}}</div></div><button class="btn btn-primary auth-submit" :disabled="loading||!destination">{{loading?'…':c.send}}</button></form>
    </section>
    <section v-else-if="step==='code'" class="login-flow code-flow">
      <p class="code-destination">{{c.codeHint}} <bdi>{{destination}}</bdi><button type="button" @click="reset">{{c.edit}}</button></p>
      <div class="otp-grid" dir="ltr" @paste="pasteOtp"><input v-for="(_,index) in digits" :key="index" :ref="el=>{if(el)otpInputs[index]=el as HTMLInputElement}" :value="digits[index]" :aria-label="`${c.codeTitle} ${index+1}`" inputmode="numeric" autocomplete="one-time-code" maxlength="1" @input="setOtpInput(index,$event)" @keydown="otpKey(index,$event)"/></div>
      <div class="error-slot" aria-live="polite"><div v-if="activeError" class="auth-alert auth-alert--error" role="alert">{{activeError}}</div></div>
      <div v-if="developmentCode" class="development-pill"><span>{{c.dev}}</span><strong>{{developmentCode}}</strong></div>
      <button class="btn btn-primary auth-submit" :disabled="loading||otpCode.length!==6" @click="confirmCode">{{loading?'…':c.verify}}</button><button class="resend-action" type="button" :disabled="loading||resendRemaining>0" @click="sendCode">{{resendLabel}}</button><button class="back-action" type="button" @click="reset">{{c.back}}</button>
    </section>
    <section v-else class="login-flow"><form class="auth-form profile-form" @submit.prevent="createAccount"><label class="auth-field"><span class="auth-label">{{c.first}}</span><input v-model="firstName" class="field" autocomplete="given-name"/></label><label class="auth-field"><span class="auth-label">{{c.last}}</span><input v-model="lastName" class="field" autocomplete="family-name"/></label><div class="error-slot wide" aria-live="polite"><div v-if="activeError" class="auth-alert auth-alert--error" role="alert">{{activeError}}</div></div><button class="btn btn-primary auth-submit wide" :disabled="loading">{{loading?'…':c.finish}}</button></form><button class="back-action" type="button" @click="reset">{{c.back}}</button></section>
  </article></main>
</template>

<style scoped>
.error-slot{min-height:0}.error-slot:has(.auth-alert){min-height:2.75rem}.error-slot .auth-alert{margin-top:0}
.login-shell{min-height:calc(100dvh - 5rem);display:grid;place-items:center;padding:clamp(1rem,3vh,2.25rem) 1rem;background:radial-gradient(circle at 50% 0,color-mix(in srgb,var(--gold) 9%,transparent),transparent 38%)}.login-card{width:min(100%,32rem);padding:clamp(1.25rem,3vw,2rem);border:1px solid var(--line);border-radius:1.6rem;background:color-mix(in srgb,var(--surface) 96%,transparent);box-shadow:0 28px 80px -52px color-mix(in srgb,var(--text) 48%,transparent);backdrop-filter:blur(16px)}.login-heading{text-align:center}.login-heading span{color:var(--gold);font-size:.68rem;font-weight:800;letter-spacing:.04em}.login-heading h1{margin:.35rem 0 0;font-family:var(--font-display);font-size:clamp(1.45rem,4vw,2rem);line-height:1.3}.login-heading p{max-width:25rem;margin:.5rem auto 0;color:var(--muted);font-size:.78rem;line-height:1.75}.login-flow{display:grid;gap:1rem;margin-top:1.25rem}.channel-tabs{display:grid;grid-template-columns:1fr 1fr;padding:.25rem;border-radius:.85rem;background:var(--bg-soft)}.channel-tabs button{min-height:2.5rem;border-radius:.65rem;color:var(--muted);font-size:.76rem;font-weight:800}.channel-tabs button.active{background:var(--surface);color:var(--text);box-shadow:0 7px 22px -17px rgba(0,0,0,.8)}.compact-form{gap:.8rem}.ltr{direction:ltr;text-align:left}.code-destination{color:var(--muted);font-size:.76rem;line-height:1.8;text-align:center}.code-destination bdi{display:inline-block;color:var(--text);font-weight:800}.code-destination button{margin-inline-start:.35rem;color:var(--gold);font-weight:800}.otp-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:.5rem}.otp-grid input{width:100%;min-width:0;aspect-ratio:1/1.05;border:1px solid var(--line);border-radius:.8rem;background:var(--bg);color:var(--text);font-size:1.3rem;font-weight:850;text-align:center;transition:.16s}.otp-grid input:focus{border-color:var(--gold);outline:0;box-shadow:0 0 0 3px color-mix(in srgb,var(--gold) 24%,transparent);transform:translateY(-1px)}.development-pill{display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:.65rem .8rem;border:1px dashed color-mix(in srgb,var(--gold) 48%,var(--line));border-radius:.8rem;background:color-mix(in srgb,var(--gold) 7%,var(--surface));font-size:.7rem}.development-pill strong{direction:ltr;letter-spacing:.18em;font-size:.95rem}.resend-action,.back-action{justify-self:center;padding:.3rem;color:var(--gold);font-size:.72rem;font-weight:800}.resend-action:disabled{color:var(--muted);cursor:not-allowed}.back-action{color:var(--muted)}.profile-form{display:grid;grid-template-columns:1fr 1fr;gap:.8rem}.profile-form .wide{grid-column:1/-1}.auth-alert{margin-top:1rem}@media(max-width:520px){.login-shell{min-height:calc(100dvh - 4rem);place-items:start center;padding:.75rem}.login-card{padding:1.15rem;border-radius:1.25rem}.login-heading p{font-size:.72rem}.login-flow{margin-top:1rem;gap:.8rem}.otp-grid{gap:.35rem}.otp-grid input{border-radius:.65rem;font-size:1.1rem}.profile-form{grid-template-columns:1fr}.profile-form .wide{grid-column:auto}}@media(max-width:350px){.otp-grid{gap:.25rem}.login-card{padding:1rem}.otp-grid input{border-radius:.55rem}}
</style>
