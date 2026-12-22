<script setup lang="ts">
const { t, locale } = useI18n()
const { request } = useApi()
const { user, loadMe } = useAuth()
const authReady = ref(false)
const props = defineProps<{ kind: "wholesale" | "export" | "retail" }>()
const route = useRoute()
const foreignOnly = props.kind !== "wholesale"
const packs = ref<any[]>([])
const sent = ref<any>(null)
const error = ref("")
const fieldErrors = ref<Record<string, string>>({})
const loading = ref(false)
const step = ref(0)
const steps = ['details','delivery','product','review']
const formElement = ref<HTMLFormElement | null>(null)
const draftReady = ref(false)
const draftSaved = ref(false)
let draftTimer: ReturnType<typeof setTimeout> | undefined
let restoring = false
const draftKey = computed(() => `ie-request:${user.value?.id}:${props.kind}`)
const form = reactive({
  name: "",
  email: "",
  phone: "",
  country: /^[A-Z]{2}$/.test(String(route.query.country || '')) && (!foreignOnly || route.query.country !== 'IR') ? String(route.query.country) : foreignOnly ? "" : "IR",
  province: "",
  city: "",
  address_line: "",
  packaging_code: "",
  order_basis: "weight" as "weight" | "quantity",
  weight_kg: 0,
  quantity: 1,
  notes: "",
})

const { data: publication } = usePublication()
const business = ref<Record<string,string>>({entity:"individual",activity:"individual",company:"",representative:"",description:""})
const market = computed(() => props.kind === "export" || form.country === "IR" ? props.kind : props.kind + "_foreign")
let serial = 0
watch([market, locale], async () => {
  const requestId = ++serial
  try {
    const list = await request<any[]>("/api/v1/packaging", { query: { channel: market.value, locale: locale.value } })
    if (requestId !== serial) return
    packs.value = list
    if (!list.some(p => p.code === form.packaging_code)) form.packaging_code = list[0]?.code || ""
  } catch {
    if (requestId === serial) { packs.value = []; error.value = t("errors.offline") }
  }
}, { immediate: true })
watch(() => form.packaging_code, code => {
  if (restoring) return
  const pack = packs.value.find(p => p.code === code)
  if (pack) {
    form.weight_kg = pack.min_weight_g / 1000
    form.quantity = pack.min_qty
  }
})
onMounted(async () => {
  await loadMe()
  if (user.value) {
    form.name = `${user.value.first_name || ""} ${user.value.last_name || ""}`.trim()
    form.email = user.value.email || ""
    form.phone = user.value.phone || ""
    try {
      const addresses = await request<any[]>('/api/v1/account/addresses')
      const address = addresses.find(a => a.is_default && (!foreignOnly || a.country !== 'IR') && (!route.query.country || a.country === route.query.country))
      if (address) {
        form.country = address.country; form.province = address.province; form.city = address.city
        form.address_line = address.line1; form.phone ||= address.phone
      }
    } catch { /* Saved addresses are optional; manual entry remains available. */ }
    if (props.kind !== "retail") {
      try {
        const saved = await request<Record<string,string>>("/api/v1/account/business")
        if (!business.value.company && business.value.activity === "individual" && business.value.entity === "individual") {
          business.value = saved
          business.value.company ||= user.value.company || ""
          if (saved.representative && !form.name.trim()) form.name = saved.representative
        }
      } catch { error.value = t("errors.offline") }
    }
    if(route.query.reorder) {
      try {
        const draft=await request<any>('/api/v1/orders/'+encodeURIComponent(String(route.query.reorder))+'/reorder')
        if(draft.channel!==props.kind || !draft.review || draft.items.length!==1) throw new Error('Request route changed')
        restoring=true
        const line=draft.items[0]
        Object.assign(form,{name:draft.customer.name || form.name,email:draft.customer.email || form.email,phone:draft.customer.phone || form.phone,
          country:draft.country,province:draft.address.province || '',city:draft.address.city || '',address_line:draft.address.line1 || '',
          packaging_code:line.packaging_code,weight_kg:line.weight_g/1000,quantity:line.quantity,order_basis:line.quantity>1?'quantity':'weight'})
        business.value.company=draft.customer.company || business.value.company
        await nextTick();restoring=false
      } catch {error.value=t('repeat.failed')}
    }
    try {
      const saved = route.query.reorder ? null : JSON.parse(sessionStorage.getItem(draftKey.value) || 'null')
      if (saved && saved.kind === props.kind && (!route.query.country || saved.form.country === route.query.country)) {
        restoring = true
        for (const key of Object.keys(form)) if (typeof saved.form?.[key] === typeof (form as any)[key]) (form as any)[key] = saved.form[key]
        if (saved.business) for (const key of Object.keys(business.value)) if (typeof saved.business[key] === 'string') business.value[key] = saved.business[key]
        step.value = Number.isInteger(saved.step) && saved.step >= 0 && saved.step <= 3 ? saved.step : 0
        await nextTick(); restoring = false
        draftSaved.value = true
      }
    } catch { /* Storage can be disabled or a draft can be malformed. */ }
  }
  draftReady.value = true
  authReady.value = true
})

watch([form,business,step], () => {
  if (!draftReady.value || !user.value || sent.value) return
  draftSaved.value = false
  if (draftTimer) clearTimeout(draftTimer)
  draftTimer = setTimeout(() => { try { sessionStorage.setItem(draftKey.value, JSON.stringify({kind:props.kind,form,business:business.value,step:step.value})); draftSaved.value = true } catch { /* Storage is optional. */ } }, 350)
}, {deep:true})
onBeforeUnmount(() => { if (draftTimer) clearTimeout(draftTimer) })
function next() {
  const fields = formElement.value?.querySelectorAll<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>(`fieldset[data-step="${step.value}"] input, fieldset[data-step="${step.value}"] select, fieldset[data-step="${step.value}"] textarea`) || []
  for (const field of fields) if (!field.checkValidity()) { field.reportValidity(); return }
  if (step.value === 2 && !validateLocal()) { error.value = Object.values(fieldErrors.value)[0]; return }
  error.value = ''; step.value = Math.min(3, step.value+1)
}

const selectedPack = computed(() => (packs.value || []).find((p: any) => p.code === form.packaging_code))
const packOptions = computed(() => (packs.value || []).map((p: any) => ({ value: p.code, label: p.title })))
const minKg = computed(() => (selectedPack.value?.min_weight_g || 1000) / 1000)
const maxKg = computed(() => (selectedPack.value?.max_weight_g || 30000) / 1000)

function validateLocal() {
  fieldErrors.value = {}
  if (!form.country) fieldErrors.value.country = t("errors.countryRequired")
  if (form.country==='IR' && !form.province) fieldErrors.value.province = t("errors.provinceRequired")
  if (!form.city) fieldErrors.value.city = t("errors.cityRequired")
  if (!form.address_line.trim()) fieldErrors.value.address_line = t("errors.addressRequired")
  if (form.weight_kg < minKg.value || form.weight_kg > maxKg.value) {
      fieldErrors.value.weight_kg = t("errors.weightRange", { field: t("product.weightKg"), min: minKg.value, max: maxKg.value })
  }
  if (form.order_basis==='quantity' && (!form.quantity || form.quantity < 1)) {
    fieldErrors.value.quantity = t("errors.quantityRequired")
  }
  return Object.keys(fieldErrors.value).length === 0
}

async function submit() {
  if (!user.value) return
  if (step.value !== 3) { next(); return }
  error.value = ""
  if (!validateLocal()) {
    error.value = Object.values(fieldErrors.value)[0]
    return
  }
  loading.value = true
  try {
    const body: any = {
      name: form.name,
      company: props.kind === "retail" ? "" : business.value.company,
      ...(props.kind === "retail" ? {} : {business:{...business.value, representative:form.name}}),
      email: form.email,
      phone: form.phone,
      country: form.country,
      province: form.province,
      city: form.city,
      address_line: form.address_line,
      packaging_code: form.packaging_code,
      order_basis: form.order_basis,
      destination: [form.city, form.province, form.country].filter(Boolean).join(", "),
      notes: form.notes,
    }
    body.weight_kg = Number(form.weight_kg)
    if(form.order_basis==='quantity') body.quantity = Number(form.quantity)
    const path = props.kind === "export" ? "export" : "wholesale"
    if (props.kind === "export") {
      body.contact_name = body.name
      body.additional_requirements = body.notes
      delete body.name
      delete body.notes
    } else {
      body.channel = props.kind
      body.buyer_type = business.value.entity
    }
    sent.value = await request(`/api/v1/${path}/requests`, { method: "POST", body })
    try { sessionStorage.removeItem(draftKey.value) } catch { /* Optional local draft. */ }
  } catch (err: any) {
    error.value = err.message || t("errors.generic")
    fieldErrors.value = err.fields || {}
    if (err.field) fieldErrors.value[err.field] = err.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="container-page max-w-2xl py-16">
    <h1 class="font-display text-4xl">{{ t('trade.' + market) }}</h1>
    <div class="mt-4 flex items-center gap-4">
      <img class="w-20 rounded-xl" src="/media/product/baklava-box.jpg.webp" alt="" />
      <div><strong>{{ t("meta.productTitle") }}</strong><p>{{ t("trade.review") }}</p></div>
    </div>
    <div v-if="!authReady" class="card mt-8 p-8">{{ t('loading') }}</div>
    <AuthSubmitGate
      v-else-if="!user && !sent"
      class="mt-8"
      title-key="auth.signInWholesale"
      hint-key="auth.signInWholesaleHint"
    />
    <div v-else-if="sent" class="card mt-8 space-y-4 p-8">
      <p>{{ t('trade.sent') }}</p>
      <p class="font-medium">{{ t('wholesale.number') }}: {{ sent.request_number }}</p>
      <div class="flex flex-wrap gap-3">
        <NuxtLinkLocale v-if="kind !== 'retail'" :to="`/negotiations/${kind === 'export' ? 'export' : 'wholesale'}/${sent.id}`" class="btn btn-primary">{{ t('neg.room') }}</NuxtLinkLocale>
        <NuxtLinkLocale v-if="user" to="/orders" class="btn btn-primary">{{ t('nav.myOrders') }}</NuxtLinkLocale>
        <NuxtLinkLocale v-else to="/wholesale/quotes" class="btn btn-primary">{{ t('wholesale.quotes') }}</NuxtLinkLocale>
        <NuxtLinkLocale v-if="!user" to="/login" class="btn btn-ghost">{{ t('nav.login') }}</NuxtLinkLocale>
        <WhatsAppButton context="wholesale" />
      </div>
    </div>
    <form v-else-if="user" ref="formElement" class="mt-8 grid gap-4 sm:grid-cols-2" @submit.prevent="submit">
      <div class="sm:col-span-2 space-y-3"><p class="text-sm text-[var(--muted)]">{{ t('neg.summary') }}</p><ol class="grid grid-cols-4 gap-2 text-xs"><li v-for="(name,index) in steps" :key="name" class="border-b-2 pb-3" :style="{borderColor:index<=step ? 'var(--accent)' : 'var(--line)'}" :aria-current="index===step ? 'step' : undefined">{{ index+1 }} · {{ t('neg.'+name) }}</li></ol><p v-if="draftSaved" class="text-xs text-[var(--muted)]" role="status">{{ t('neg.draft') }}</p></div>
      <fieldset v-show="step===0" :disabled="step!==0" data-step="0" class="sm:col-span-2 grid gap-4 sm:grid-cols-2">
      <p class="sm:col-span-2" v-if="selectedPack">{{ t("commerce.minimum_g") }} · {{ Math.max(selectedPack.min_weight_g * selectedPack.min_qty, publication?.content.minimum_g[market] || 0) }}</p>
      <label class="text-sm">{{ t('account.fullName') }}
        <input v-model="form.name" required class="field mt-1" :placeholder="t('checkout.firstName')" />
      </label>
      <BusinessFields v-if="kind !== 'retail'" v-model="business" />
      <label class="text-sm">{{ t('checkout.email') }}
        <input v-model="form.email" type="email" required class="field mt-1" :placeholder="t('checkout.email')" />
      </label>
      <label class="text-sm">{{ t('checkout.phone') }}
        <input v-model="form.phone" required class="field mt-1" :placeholder="t('checkout.phone')" />
      </label>
      </fieldset>
      <fieldset v-show="step===1" :disabled="step!==1" data-step="1" class="sm:col-span-2 grid gap-4 sm:grid-cols-2">
      <LocationFields :foreign-only="foreignOnly" v-model:country="form.country" v-model:province="form.province" v-model:city="form.city" required class="contents" />
      <label class="text-sm sm:col-span-2">{{ t('checkout.exactAddress') }}
        <input v-model="form.address_line" required class="field mt-1" :class="{ 'field-invalid': fieldErrors.address_line }" :placeholder="t('checkout.line1')" />
      </label>
      </fieldset>
      <fieldset v-show="step===2" :disabled="step!==2" data-step="2" class="sm:col-span-2 grid gap-4 sm:grid-cols-2">
      <label class="text-sm sm:col-span-2">{{ t('product.packaging') }}
        <AppSelect v-model="form.packaging_code" class="mt-1" :options="packOptions" />
      </label>
      <fieldset class="sm:col-span-2 grid gap-3 sm:grid-cols-2">
        <legend class="text-sm font-medium">{{ t('b2b.orderBasis') }}</legend>
        <label class="flex items-center gap-2"><input v-model="form.order_basis" type="radio" value="weight" /> {{ t('b2b.byWeight') }}</label>
        <label class="flex items-center gap-2"><input v-model="form.order_basis" type="radio" value="quantity" /> {{ t('b2b.byQuantity') }}</label>
      </fieldset>
      <label class="text-sm">{{ t('product.baklavaPerPackage') }} · {{ t('product.weightKg') }}
        <input v-model.number="form.weight_kg" type="number" step="0.001" :min="minKg" :max="maxKg" required class="field mt-1" :class="{ 'field-invalid': fieldErrors.weight_kg }" />
        <span class="mt-1 block text-xs text-[var(--muted)]">{{ t('errors.weightRange', { field: t('product.weightKg'), min: minKg, max: maxKg }) }}</span>
      </label>
      <label v-if="form.order_basis==='quantity'" class="text-sm">{{ t('product.quantityPackages') }}
        <input v-model.number="form.quantity" type="number" :min="selectedPack?.min_qty" :max="selectedPack?.max_qty" required class="field mt-1" :class="{ 'field-invalid': fieldErrors.quantity }" />
      </label>
      <label class="text-sm sm:col-span-2">{{ t('wholesale.notes') }}
        <textarea v-model="form.notes" class="field mt-1" :placeholder="t('wholesale.notes')" />
      </label>
      </fieldset>
      <section v-if="step===3" class="card p-5 space-y-3 sm:col-span-2"><h2 class="font-display text-2xl">{{ t('neg.review') }}</h2><p>{{ form.name }} · {{ form.email }} · {{ form.phone }}</p><p>{{ business.company }}</p><p>{{ form.country }} / {{ form.province }} / {{ form.city }} · {{ form.address_line }}</p><p>{{ selectedPack?.title }} · {{ form.order_basis==='weight' ? form.weight_kg+' '+t('product.kg') : form.quantity+' '+t('product.quantityPackages')+' × '+form.weight_kg+' '+t('product.kg') }}</p><p class="whitespace-pre-wrap">{{ form.notes }}</p></section>
      <p v-if="error" class="sm:col-span-2 text-sm text-rose-700">{{ error }}</p>
      <div class="sm:col-span-2 flex flex-wrap gap-3">
        <button v-if="step>0" type="button" class="btn btn-ghost" :disabled="loading" @click="step--">{{ t('neg.back') }}</button>
        <button v-if="step<3" type="button" class="btn btn-primary" data-testid="request-next" @click="next">{{ t('neg.next') }}</button>
        <button v-else class="btn btn-primary" :disabled="loading || !selectedPack || !form.country">{{ loading ? t('loading') : t('actions.submit') }}</button>
        <WhatsAppButton context="wholesale" />
      </div>
    </form>
  </div>
</template>
