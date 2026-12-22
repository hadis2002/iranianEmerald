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
const manualRegion = ref(false)
const manualTown = ref(false)
const foreign = computed(()=>!!countryCode.value && countryCode.value!=='IR')
const provinceOptions = computed(() => [...provinces.value.map((item) => ({ value: item.code, label: item.name })),...(foreign.value?[{value:'__manual__',label:t('geo.otherRegion')}]:[])])
const cityOptions = computed(() => [...cities.value.map((item) => ({ value: item.code, label: item.name })),...(foreign.value?[{value:'__manual__',label:t('geo.otherCity')}]:[])])
// Saved foreign addresses may contain a human-readable name rather than a dataset code.
const provinceValue=computed(()=>provinces.value.find(item=>item.code===props.province||item.name===props.province)?.code||props.province)
const cityValue=computed(()=>cities.value.find(item=>item.code===props.city||item.name===props.city)?.code||props.city)
const useManualRegion = computed(()=>foreign.value && !loadingProvinces.value && (manualRegion.value || !provinces.value.length || (!!props.province && !provinces.value.some(p=>p.code===props.province || p.name===props.province))))
const useManualTown = computed(()=>foreign.value && !loadingCities.value && (manualTown.value || !cities.value.length || (!!props.city && !cities.value.some(c=>c.code===props.city || c.name===props.city))))

const mounted = ref(false)
const countryCode = computed(() => props.domesticOnly ? DOMESTIC_COUNTRY : props.country)
watch(countryCode,()=>{manualRegion.value=false;manualTown.value=false})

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
  if(code==='__manual__') {manualRegion.value=true;emit('update:province','');emit('update:city','');return}
  if (code === props.province) return
  emit("update:province", code)
  emit("update:city", "")
}
function setCity(code:string) {
  if(code==='__manual__') {manualTown.value=true;emit('update:city','');return}
  emit('update:city',code)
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
    <label v-if="useManualRegion">{{ t('checkout.province') }}<input :value="province" class="field" maxlength="120" data-testid="loc-province-manual" @input="emit('update:province',($event.target as HTMLInputElement).value)" /></label>
    <AppSelect
      v-else
      :model-value="provinceValue"
      :options="provinceOptions"
      :placeholder="domesticOnly || country ? t('checkout.province') : t('errors.selectCountryFirst')"
      :required="required"
      :disabled="!domesticOnly && !country"
      :loading="loadingProvinces"
      searchable
      testid="loc-province"
      @update:model-value="setProvince"
    />
    <label v-if="useManualTown">{{ t('checkout.city') }}<input :value="city" class="field" :required="required" maxlength="120" data-testid="loc-city-manual" @input="emit('update:city',($event.target as HTMLInputElement).value)" /></label>
    <AppSelect
      v-else
      :model-value="cityValue"
      :options="cityOptions"
      :placeholder="province ? t('checkout.city') : t('errors.selectProvinceFirst')"
      :required="required"
      :disabled="!province"
      :loading="loadingCities"
      searchable
      testid="loc-city"
      @update:model-value="setCity"
    />
    <p v-if="useManualRegion || useManualTown" class="sm:col-span-2 text-xs text-[var(--muted)]">{{ t('geo.manualHint') }}</p>
    <p v-if="error" class="sm:col-span-2 text-sm text-rose-700">{{ error }}</p>
  </div>
</template>
