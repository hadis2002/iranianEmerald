<script setup lang="ts">
const props = defineProps<{
  country: string
  province: string
  city: string
  required?: boolean
  /** Retail Iran checkout: hide country, keep province/city for IR only */
  domesticOnly?: boolean
  foreignOnly?: boolean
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

const countryOptions = computed(() => countries.value.filter(item => !props.foreignOnly || item.code !== "IR").map((item) => ({ value: item.code, label: item.name })))
const provinceOptions = computed(() => provinces.value.map((item) => ({ value: item.code, label: item.name })))
const cityOptions = computed(() => cities.value.map((item) => ({ value: item.code, label: item.name })))

const mounted = ref(false)
const countryCode = computed(() => props.domesticOnly ? DOMESTIC_COUNTRY : props.country)

onMounted(() => {
  if (props.domesticOnly && props.country !== DOMESTIC_COUNTRY) emit("update:country", DOMESTIC_COUNTRY)
  mounted.value = true
})

// Invalidate late responses on destination or language changes, including saved addresses.
function locationOptions(
  resource: "countries" | "provinces" | "cities",
  rows: Ref<any[]>, pending: Ref<boolean>, query: () => Record<string, string> | null,
) {
  watch(() => mounted.value ? query() : null, async (params, _, cleanup) => {
    let current = true
    cleanup(() => { current = false })
    rows.value = []
    pending.value = !!params
    if (!params) return
    error.value = ""
    try {
      const result = await request<Record<string, any[]>>("/api/v1/locations/" + resource, { query: params })
      if (current) rows.value = result[resource] || []
    } catch (err: any) {
      if (current) error.value = err.message || t("errors.offline")
    } finally {
      if (current) pending.value = false
    }
  })
}

locationOptions("countries", countries, loadingCountries, () => props.domesticOnly ? null : { locale: locale.value })
locationOptions("provinces", provinces, loadingProvinces, () => countryCode.value
  ? { country: countryCode.value, locale: locale.value } : null)
locationOptions("cities", cities, loadingCities, () => countryCode.value && props.province
  ? { country: countryCode.value, province: props.province, locale: locale.value } : null)

function setCountry(code: string) {
  if (code === props.country) return
  emit("update:country", code)
  emit("update:province", "")
  emit("update:city", "")
}

function setProvince(code: string) {
  if (code === props.province) return
  emit("update:province", code)
  emit("update:city", "")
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
