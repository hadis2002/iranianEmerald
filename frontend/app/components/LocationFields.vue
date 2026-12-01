<script setup lang="ts">
const props = defineProps<{
  country: string
  province: string
  city: string
  required?: boolean
  /** Retail Iran checkout: hide country, keep province/city for IR only */
  domesticOnly?: boolean
}>()

const DOMESTIC_COUNTRY = "IR"
const emit = defineEmits<{
  "update:country": [string]
  "update:province": [string]
  "update:city": [string]
}>()

const { t, locale } = useI18n()
const { request } = useApi()
const countries = ref<any[]>([])
const provinces = ref<any[]>([])
const cities = ref<any[]>([])
const loadingCountries = ref(false)
const loadingProvinces = ref(false)
const loadingCities = ref(false)
const error = ref("")

const countryOptions = computed(() => countries.value.map((item) => ({ value: item.code, label: item.name })))
const provinceOptions = computed(() => provinces.value.map((item) => ({ value: item.code, label: item.name })))
const cityOptions = computed(() => cities.value.map((item) => ({ value: item.code, label: item.name })))

async function loadCountries() {
  loadingCountries.value = true
  error.value = ""
  try {
    const data = await request<any>("/api/v1/locations/countries", { query: { locale: locale.value } })
    countries.value = data.countries || []
  } catch (err: any) {
    error.value = err.message || t("errors.offline")
  } finally {
    loadingCountries.value = false
  }
}

async function loadProvinces(code: string) {
  loadingProvinces.value = true
  provinces.value = []
  cities.value = []
  try {
    if (!code) return
    const data = await request<any>("/api/v1/locations/provinces", { query: { country: code, locale: locale.value } })
    provinces.value = data.provinces || []
  } finally {
    loadingProvinces.value = false
  }
}

async function loadCities(country: string, province: string) {
  loadingCities.value = true
  cities.value = []
  try {
    if (!country || !province) return
    const data = await request<any>("/api/v1/locations/cities", { query: { country, province, locale: locale.value } })
    cities.value = data.cities || []
  } finally {
    loadingCities.value = false
  }
}

onMounted(async () => {
  if (props.domesticOnly) {
    if (props.country !== DOMESTIC_COUNTRY) emit("update:country", DOMESTIC_COUNTRY)
    await loadProvinces(DOMESTIC_COUNTRY)
    if (props.province) await loadCities(DOMESTIC_COUNTRY, props.province)
    return
  }
  await loadCountries()
  if (props.country) await loadProvinces(props.country)
  if (props.country && props.province) await loadCities(props.country, props.province)
})

watch(() => locale.value, async () => {
  if (props.domesticOnly) {
    await loadProvinces(DOMESTIC_COUNTRY)
    if (props.province) await loadCities(DOMESTIC_COUNTRY, props.province)
    return
  }
  await loadCountries()
  if (props.country) await loadProvinces(props.country)
  if (props.country && props.province) await loadCities(props.country, props.province)
})

function setCountry(code: string) {
  if (code === props.country) return
  emit("update:country", code)
  emit("update:province", "")
  emit("update:city", "")
  loadProvinces(code)
}

function setProvince(code: string) {
  if (code === props.province) return
  emit("update:province", code)
  emit("update:city", "")
  loadCities(props.domesticOnly ? DOMESTIC_COUNTRY : props.country, code)
}
</script>

<template>
  <div class="contents">
    <AppSelect
      v-if="!domesticOnly"
      :model-value="country"
      :options="countryOptions"
      :placeholder="loadingCountries ? t('loading') : t('checkout.country')"
      :required="required"
      :loading="loadingCountries"
      searchable
      testid="loc-country"
      @update:model-value="setCountry"
    />
    <AppSelect
      :model-value="province"
      :options="provinceOptions"
      :placeholder="domesticOnly || country ? t('checkout.province') : t('errors.selectCountryFirst')"
      :required="required"
      :disabled="!domesticOnly && !country"
      :loading="loadingProvinces"
      searchable
      testid="loc-province"
      @update:model-value="setProvince"
    />
    <AppSelect
      :model-value="city"
      :options="cityOptions"
      :placeholder="province ? t('checkout.city') : t('errors.selectProvinceFirst')"
      :required="required"
      :disabled="!province"
      :loading="loadingCities"
      searchable
      testid="loc-city"
      @update:model-value="emit('update:city', $event)"
    />
    <p v-if="error" class="sm:col-span-2 text-sm text-rose-700">{{ error }}</p>
  </div>
</template>
