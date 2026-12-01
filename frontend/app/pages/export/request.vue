<script setup lang="ts">
const { t } = useI18n()
const { request } = useApi()
const { user, loadMe } = useAuth()
const authReady = ref(false)
const { data: packs } = await useLocaleAsyncData("ex-packs", (loc) =>
  request<any[]>("/api/v1/packaging", { query: { channel: "export", locale: loc } }).catch(() => [])
)
const sent = ref<any>(null)
const error = ref("")
const fieldErrors = ref<Record<string, string>>({})
const loading = ref(false)
const form = reactive({
  contact_name: "",
  company: "",
  email: "",
  phone: "",
  country: "IR",
  province: "",
  city: "",
  address_line: "",
  packaging_code: "export",
  order_basis: "weight" as "weight" | "quantity",
  weight_kg: 5,
  quantity: 2,
  currency: "USD",
  additional_requirements: "",
})

onMounted(async () => {
  await loadMe()
  authReady.value = true
  if (user.value) {
    form.contact_name = `${user.value.first_name || ""} ${user.value.last_name || ""}`.trim()
    form.email = user.value.email || ""
    form.phone = user.value.phone || ""
    form.company = user.value.company || ""
  }
})

const selectedPack = computed(() => (packs.value || []).find((p: any) => p.code === form.packaging_code))
const minKg = computed(() => (selectedPack.value?.min_weight_g || 1000) / 1000)
const maxKg = computed(() => (selectedPack.value?.max_weight_g || 25000) / 1000)
const exportPacks = computed(() => (packs.value || []).filter((p: any) => p.code !== "bulk"))
const packOptions = computed(() => exportPacks.value.map((p: any) => ({ value: p.code, label: p.title })))
const currencyOptions = [
  { value: "USD", label: "USD" },
  { value: "EUR", label: "EUR" },
  { value: "TRY", label: "TRY" },
]

function validateLocal() {
  fieldErrors.value = {}
  if (!form.contact_name.trim()) fieldErrors.value.contact_name = t("errors.nameRequired")
  if (!form.company.trim()) fieldErrors.value.company = t("errors.companyRequired")
  if (!form.country) fieldErrors.value.country = t("errors.countryRequired")
  if (!form.province) fieldErrors.value.province = t("errors.provinceRequired")
  if (!form.city) fieldErrors.value.city = t("errors.cityRequired")
  if (!form.address_line.trim()) fieldErrors.value.address_line = t("errors.addressRequired")
  if (form.order_basis === "weight") {
    const kg = Number(form.weight_kg)
    if (!kg || kg < minKg.value || kg > maxKg.value) {
      fieldErrors.value.weight_kg = t("errors.weightRange", { field: t("product.weightKg"), min: minKg.value, max: maxKg.value })
    }
  } else if (!Number(form.quantity)) {
    fieldErrors.value.quantity = t("errors.quantityRequired")
  }
  return !Object.keys(fieldErrors.value).length
}

async function submit() {
  if (!user.value) return
  error.value = ""
  if (!validateLocal()) {
    error.value = Object.values(fieldErrors.value)[0]
    return
  }
  loading.value = true
  try {
    const body: any = {
      contact_name: form.contact_name,
      company: form.company,
      email: form.email,
      phone: form.phone,
      country: form.country,
      province: form.province,
      city: form.city,
      address_line: form.address_line,
      packaging_code: form.packaging_code,
      order_basis: form.order_basis,
      currency: form.currency,
      destination: [form.city, form.province, form.country].filter(Boolean).join(", "),
      additional_requirements: form.additional_requirements,
    }
    if (form.order_basis === "weight") body.weight_kg = Number(form.weight_kg)
    else body.quantity = Number(form.quantity)
    sent.value = await request("/api/v1/export/requests", { method: "POST", body })
    if (import.meta.client) localStorage.setItem("ex-token", sent.value.access_token)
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
    <h1 class="font-display text-4xl">{{ t('export.request') }}</h1>
    <div v-if="!authReady" class="card mt-8 p-8">{{ t('loading') }}</div>
    <AuthSubmitGate
      v-else-if="!user && !sent"
      class="mt-8"
      title-key="auth.signInExport"
      hint-key="auth.signInExportHint"
    />
    <div v-else-if="sent" class="card mt-8 space-y-4 p-8">
      <p>{{ t('export.submittedLong') }}</p>
      <p class="font-medium">{{ sent.request_number }}</p>
      <div class="flex flex-wrap gap-3">
        <NuxtLinkLocale v-if="user" to="/orders" class="btn btn-primary">{{ t('nav.myOrders') }}</NuxtLinkLocale>
        <NuxtLinkLocale v-else to="/export/quotes" class="btn btn-primary">{{ t('export.quotes') }}</NuxtLinkLocale>
        <NuxtLinkLocale v-if="!user" to="/login" class="btn btn-ghost">{{ t('nav.login') }}</NuxtLinkLocale>
        <WhatsAppButton context="export" />
      </div>
    </div>
    <form v-else-if="user" class="mt-8 grid gap-4 sm:grid-cols-2" @submit.prevent="submit">
      <label class="text-sm">{{ t('account.fullName') }}
        <input v-model="form.contact_name" required class="field mt-1" :class="{ 'field-invalid': fieldErrors.contact_name }" :placeholder="t('checkout.firstName')" />
      </label>
      <label class="text-sm">{{ t('wholesale.company') }}
        <input v-model="form.company" required class="field mt-1" :class="{ 'field-invalid': fieldErrors.company }" :placeholder="t('wholesale.company')" />
      </label>
      <label class="text-sm">{{ t('checkout.email') }}
        <input v-model="form.email" type="email" required class="field mt-1" :placeholder="t('checkout.email')" />
      </label>
      <label class="text-sm">{{ t('checkout.phone') }}
        <input v-model="form.phone" required class="field mt-1" :placeholder="t('checkout.phone')" />
      </label>
      <LocationFields v-model:country="form.country" v-model:province="form.province" v-model:city="form.city" required />
      <label class="text-sm sm:col-span-2">{{ t('checkout.exactAddress') }}
        <input v-model="form.address_line" required class="field mt-1" :placeholder="t('checkout.line1')" />
      </label>
      <label class="text-sm sm:col-span-2">{{ t('product.packaging') }}
        <AppSelect v-model="form.packaging_code" class="mt-1" :options="packOptions" />
      </label>
      <fieldset class="sm:col-span-2 grid gap-3 sm:grid-cols-2">
        <legend class="text-sm font-medium">{{ t('b2b.orderBasis') }}</legend>
        <label class="flex items-center gap-2"><input v-model="form.order_basis" type="radio" value="weight" /> {{ t('b2b.byWeight') }}</label>
        <label class="flex items-center gap-2"><input v-model="form.order_basis" type="radio" value="quantity" /> {{ t('b2b.byQuantity') }}</label>
      </fieldset>
      <label v-if="form.order_basis === 'weight'" class="text-sm">{{ t('product.weightKg') }}
        <input v-model.number="form.weight_kg" type="number" step="0.1" min="0.1" required class="field mt-1" :class="{ 'field-invalid': fieldErrors.weight_kg }" />
      </label>
      <label v-else class="text-sm">{{ t('product.quantityPackages') }}
        <input v-model.number="form.quantity" type="number" min="1" required class="field mt-1" />
      </label>
      <label class="text-sm">{{ t('export.currency') }}
        <AppSelect v-model="form.currency" class="mt-1" :options="currencyOptions" />
      </label>
      <label class="text-sm sm:col-span-2">{{ t('export.extra') }}
        <textarea v-model="form.additional_requirements" class="field mt-1" :placeholder="t('export.extra')" />
      </label>
      <p v-if="error" class="sm:col-span-2 text-sm text-rose-700">{{ error }}</p>
      <div class="sm:col-span-2 flex flex-wrap gap-3">
        <button class="btn btn-primary" :disabled="loading">{{ loading ? t('loading') : t('actions.submit') }}</button>
        <WhatsAppButton context="export" />
      </div>
    </form>
  </div>
</template>
