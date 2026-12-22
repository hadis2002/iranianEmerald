<script setup lang="ts">
import BankCardPanel from "~/components/checkout/BankCardPanel.vue"
import { quoteLineFor } from "~/composables/useCart"

const { t, locale } = useI18n()
const localePath = useLocalePath()
const { request, upload } = useApi()
const { user, authStatus } = useAuth()
const { items, restore, refresh, quote, clearAfterSuccessfulCheckout } = useCart()
const { save: saveTracking } = useTracking()
const { formatStoreMoney:formatMoney } = useFormatMoney()
const {
  file: receiptFile,
  previewUrl: receiptPreview,
  error: receiptPickerError,
  picking: receiptPicking,
  displayName: receiptDisplayName,
  isPdf: receiptIsPdf,
  clear: clearReceipt,
  onInputChange: onReceiptPick,
} = useReceiptPicker()
const { fieldErrors, receiptRequiredError, validateForm, clearErrors, firstInvalidFieldId } = useCheckoutValidation()

const submitting = ref(false)
const uploadPhase = ref<"" | "creating" | "uploading">("")
const error = ref("")
const bank = ref<any>(null)
const receivingVersion = ref<number>()
const shipping = ref("")
const methods = ref<any[]>([])
const reference = ref("")
const paidOn = ref("")
const declaredAmount = ref<number>()
watch(() => quote.value?.total, total => { declaredAmount.value = total ? Number(total) : undefined })
const accepted = ref<number | null>(null)
const addresses = ref<any[]>([])
const saveAddress = ref(false)
const different = ref(false)
const recipient = reactive({ name:"",phone:"" })
const selection = ref("")
const { show } = useToast()
watch(user, async current => {
  addresses.value = []
  if (!current || import.meta.server) return
  try {
    const rows = await request<any[]>("/api/v1/account/addresses")
    if (user.value?.id === current.id) addresses.value = rows.filter(row => row.country === "IR")
  } catch { show(t("errors.offline"),"err") }
}, {immediate:true})
async function applyAddress() {
  const row = addresses.value.find(a => a.id === selection.value)
  if (!row) return
  form.province = row.province || ""
  await nextTick()
  form.city = row.city
  form.line1 = [row.line1,row.line2].filter(Boolean).join(" ")
  form.postal_code = row.postal_code || ""
  different.value = true
  recipient.name = row.full_name
  recipient.phone = row.phone
  saveAddress.value = false
}
async function chooseShipping() {
  quote.value = null
  if (shipping.value) await refresh(shipping.value, form.country)
}
const pendingOrder = ref<{ id: string; order_number: string; tracking_token: string } | null>(null)
const idempotencyKey = ref("")

const authReady = computed(() => authStatus.value !== "booting")

const form = reactive({
  first_name: "",
  last_name: "",
  email: "",
  phone: "",
  country: "IR",
  city: "",
  province: "",
  postal_code: "",
  line1: "",
  notes: "",
})

onMounted(async () => {
  restore()
  if (import.meta.client) {
    idempotencyKey.value = sessionStorage.getItem("damghan-checkout-idempotency") || createRequestId()
    sessionStorage.setItem("damghan-checkout-idempotency", idempotencyKey.value)
    const raw = sessionStorage.getItem("damghan-checkout-pending-order")
    if (raw) {
      try {
        pendingOrder.value = JSON.parse(raw)
      } catch {
        sessionStorage.removeItem("damghan-checkout-pending-order")
      }
    }
  }
  fillFormFromUser()
  await Promise.all([
    request<any[]>("/api/v1/shipping", { query: { country: "IR", locale: locale.value } })
      .then(async rows => {
        methods.value = rows.filter(row => row.currency === "IRR")
        shipping.value = methods.value.length === 1 ? methods.value[0].code : ""
        await chooseShipping()
      }).catch(() => { error.value = t("errors.offline") }),
    request<any>("/api/v1/public-config")
      .then((cfg) => {
        bank.value = cfg.bank
        receivingVersion.value = cfg.receiving_version
      })
      .catch(() => {
        bank.value = null
      }),
  ])
})

const availableMethods = computed(() => methods.value.filter(method =>
  method.code !== "tehran-express" || (
    (!form.province || ["تهران","tehran"].includes(form.province.toLowerCase())) &&
    (!form.city || ["تهران","tehran"].includes(form.city.trim().toLowerCase()))
  ),
))
watch(availableMethods, options => {
  if (shipping.value && !options.some(m => m.code === shipping.value)) {
    shipping.value = ""
    quote.value = null
  }
})
watch(user, () => fillFormFromUser())

function fillFormFromUser() {
  if (!user.value || pendingOrder.value) return
  form.first_name ||= user.value.first_name || ""
  form.last_name ||= user.value.last_name || ""
  form.email ||= user.value.email || ""
  form.phone ||= user.value.phone || ""
}

watch(receiptFile, (f) => {
  if (f) receiptRequiredError.value = ""
})

function stepLabel(n: number) {
  if (locale.value === "fa") {
    const faDigits = ["۰", "۱", "۲", "۳", "۴", "۵"]
    return faDigits[n] ?? String(n)
  }
  return String(n)
}

function formatWeight(w: number) {
  const locCode = locale.value === "fa" ? "fa-IR" : locale.value
  return `${new Intl.NumberFormat(locCode).format(w)} ${t("product.g")}`
}

function lineSummary(item: (typeof items.value)[0]) {
  return retailLineBreakdown(quoteLineFor(item, quote.value))
}

function persistPendingOrder(order: { id: string; order_number: string; tracking_token: string }) {
  pendingOrder.value = order
  if (import.meta.client) {
    sessionStorage.setItem("damghan-checkout-pending-order", JSON.stringify(order))
    saveTracking(order.order_number, order.tracking_token)
  }
}

function clearPendingOrder() {
  pendingOrder.value = null
  if (import.meta.client) {
    sessionStorage.removeItem("damghan-checkout-pending-order")
    sessionStorage.removeItem("damghan-checkout-idempotency")
  }
}

function checkoutPayload() {
  return {
    terms_version: accepted.value,
    items: items.value,
    customer: { first_name: form.first_name, last_name: form.last_name, email: form.email, phone: form.phone },
    address: {
      full_name: different.value ? recipient.name.trim() : `${form.first_name} ${form.last_name}`.trim(),
      phone: different.value ? recipient.phone : form.phone,
      country: "IR",
      city: form.city,
      province: form.province,
      postal_code: form.postal_code,
      line1: form.line1,
    },
    shipping_code: shipping.value,
    receiving_version: receivingVersion.value,
    expected_total: quote.value?.total,
    notes: form.notes,
    guest_email: form.email,
    idempotency_key: idempotencyKey.value || createRequestId(),
  }
}

function orderHasStoredReceipt(data: any): boolean {
  const payments = data?.payments
  if (!Array.isArray(payments)) return false
  return payments.some((p: any) => p?.has_receipt === true || p?.status === "receipt_submitted")
}

function persistOrderFromApi(data: any) {
  if (!data?.id || !data?.order_number || !data?.tracking_token) return
  persistPendingOrder({
    id: data.id,
    order_number: data.order_number,
    tracking_token: data.tracking_token,
  })
}

async function uploadReceiptForOrder(orderId: string, trackingToken: string, file: File) {
  uploadPhase.value = "uploading"
  return await upload<any>(`/api/v1/orders/${orderId}/receipt`, () => {
    const body = new FormData()
    body.append("file", file)
    body.append("tracking_token", trackingToken)
    body.append("reference", reference.value.trim())
    body.append("paid_on", paidOn.value)
    body.append("declared_amount", String(declaredAmount.value))
    return body
  })
}

async function completeCheckoutWithReceipt(file: File) {
  uploadPhase.value = "creating"
  return await upload<any>("/api/v1/checkout/complete", () => {
    const body = new FormData()
    body.append("payload", JSON.stringify(checkoutPayload()))
    body.append("receipt", file)
    body.append("reference", reference.value.trim())
    body.append("paid_on", paidOn.value)
    body.append("declared_amount", String(declaredAmount.value))
    return body
  })
}

async function scrollToFirstError() {
  await nextTick()
  const id = firstInvalidFieldId()
  if (!id) return
  document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "center" })
  const el = document.getElementById(id)
  if (el && "focus" in el) (el as HTMLElement).focus()
}

async function submit() {
  if (accepted.value == null) { error.value = t("commerce.agreed"); return }
  if (submitting.value || !shipping.value || !quote.value) return
  if (!paidOn.value || Number(declaredAmount.value) !== Number(quote.value.total)) {
    error.value = t("errors.validation")
    return
  }
  if (!/^[a-zA-Z0-9-]{4,80}$/.test(reference.value.trim())) { error.value = t("trade.reference"); return }
  if (!user.value) {
    await navigateTo(localePath({ path: "/login", query: { redirect: "/checkout" } }))
    return
  }
  clearErrors()
  if (receiptPickerError.value) {
    await scrollToFirstError()
    return
  }
  if (!validateForm(form, !!receiptFile.value)) {
    await scrollToFirstError()
    return
  }

  const cartSnapshot = JSON.stringify(items.value)
  submitting.value = true
  error.value = ""
  uploadPhase.value = ""

  try {
    const file = receiptFile.value!
    let response: any

    if (pendingOrder.value) {
      response = await uploadReceiptForOrder(pendingOrder.value.id, pendingOrder.value.tracking_token, file)
    } else {
      response = await completeCheckoutWithReceipt(file)
    }

    if (!orderHasStoredReceipt(response)) {
      persistOrderFromApi(response)
      error.value = t("checkout.receiptUploadFailed")
      return
    }

    const order = {
      id: response.id,
      order_number: response.order_number,
      tracking_token: response.tracking_token || pendingOrder.value?.tracking_token,
    }

    if (order.tracking_token) {
      saveTracking(order.order_number, order.tracking_token)
    }
    if (saveAddress.value && user.value) {
      try { await request("/api/v1/account/addresses", {method:"POST",body:checkoutPayload().address}) }
      catch { show(t("errors.offline"),"err") }
    }
    clearAfterSuccessfulCheckout(cartSnapshot)
    clearPendingOrder()
    clearReceipt()
    await navigateTo(
      localePath(
        `/orders/confirmation?order=${encodeURIComponent(order.order_number)}`,
      ),
    )
  } catch (err: any) {
    if (err?.code === "receipt_required" || err?.field === "receipt") {
      receiptRequiredError.value = t("checkout.receiptRequired")
    }
    const receiptPhase = uploadPhase.value === "uploading" || !!pendingOrder.value
    error.value = receiptPhase ? t("checkout.receiptUploadFailed") : err.message || t("errors.generic")
    if (pendingOrder.value) {
      persistPendingOrder(pendingOrder.value)
    }
  } finally {
    submitting.value = false
    uploadPhase.value = ""
  }
}

const submitLabel = computed(() => {
  if (uploadPhase.value === "creating") return t("checkout.creatingOrder")
  if (uploadPhase.value === "uploading") return t("checkout.uploadingReceipt")
  if (pendingOrder.value) return t("checkout.retryReceiptUpload")
  return t("checkout.submitOrderReceipt")
})

function fieldClass(name: string) {
  return fieldErrors[name] ? "field field--invalid" : "field"
}
</script>

<template>
  <div class="retail-flow container-page retail-flow--checkout">
    <header class="retail-flow__head">
      <p class="retail-flow__kicker">{{ t("brand.name") }}</p>
      <h1 class="retail-flow__title font-display">{{ t("checkout.title") }}</h1>
      <p class="retail-flow__subtitle">{{ t("checkout.iranRetailNote") }}</p>
    </header>

    <div v-if="!items.length && !pendingOrder" class="retail-flow__empty">
      <p class="retail-flow__empty-lead">{{ t("cart.emptyLead") }}</p>
      <NuxtLinkLocale to="/product" class="btn btn-primary retail-flow__empty-cta">{{ t("cart.viewProduct") }}</NuxtLinkLocale>
    </div>
    <div v-else-if="!authReady" class="retail-flow__loading">{{ t("loading") }}</div>
    <AuthSubmitGate v-else-if="!user" class="retail-flow__auth-gate" title-key="auth.signInCheckout" hint-key="auth.signInCheckoutHint" />

    <form v-else class="retail-flow__checkout" novalidate @submit.prevent="submit">
      <div class="retail-flow__checkout-main">
        <p v-if="pendingOrder" class="retail-flow__banner retail-flow__banner--info" role="status">
          {{ t("checkout.orderCreatedUploadReceipt") }}
          <span class="font-medium" dir="ltr">{{ pendingOrder.order_number }}</span>
        </p>

        <section class="retail-flow__section retail-flow__section--step">
          <header class="retail-flow__step-head">
            <span class="retail-flow__step-badge" aria-hidden="true">{{ stepLabel(1) }}</span>
            <h2 class="retail-flow__section-title">{{ t("checkout.customer") }}</h2>
          </header>
          <div class="retail-flow__fields retail-flow__fields--2">
            <label class="retail-flow__field" :class="{ 'retail-flow__field--error': fieldErrors.first_name }">
              {{ t("checkout.firstName") }}
              <input id="checkout-field-first_name" v-model="form.first_name" :class="fieldClass('first_name')" autocomplete="given-name" :placeholder="t('checkout.firstName')" :disabled="!!pendingOrder" :aria-invalid="!!fieldErrors.first_name" />
              <span v-if="fieldErrors.first_name" class="retail-flow__field-error">{{ fieldErrors.first_name }}</span>
            </label>
            <label class="retail-flow__field" :class="{ 'retail-flow__field--error': fieldErrors.last_name }">
              {{ t("checkout.lastName") }}
              <input id="checkout-field-last_name" v-model="form.last_name" :class="fieldClass('last_name')" autocomplete="family-name" :placeholder="t('checkout.lastName')" :disabled="!!pendingOrder" :aria-invalid="!!fieldErrors.last_name" />
              <span v-if="fieldErrors.last_name" class="retail-flow__field-error">{{ fieldErrors.last_name }}</span>
            </label>
            <label class="retail-flow__field retail-flow__field--wide" :class="{ 'retail-flow__field--error': fieldErrors.email }">
              {{ t("checkout.email") }}
              <input id="checkout-field-email" v-model="form.email" type="email" :class="fieldClass('email')" autocomplete="email" :placeholder="t('checkout.email')" :disabled="!!pendingOrder" :aria-invalid="!!fieldErrors.email" />
              <span v-if="fieldErrors.email" class="retail-flow__field-error">{{ fieldErrors.email }}</span>
            </label>
            <label class="retail-flow__field retail-flow__field--wide" :class="{ 'retail-flow__field--error': fieldErrors.phone }">
              {{ t("checkout.phone") }}
              <input id="checkout-field-phone" v-model="form.phone" type="tel" :class="fieldClass('phone')" autocomplete="tel" inputmode="tel" :placeholder="t('checkout.phone')" :disabled="!!pendingOrder" :aria-invalid="!!fieldErrors.phone" />
              <span v-if="fieldErrors.phone" class="retail-flow__field-error">{{ fieldErrors.phone }}</span>
            </label>
          </div>
        </section>

        <section class="retail-flow__section retail-flow__section--step">
          <header class="retail-flow__step-head">
            <span class="retail-flow__step-badge" aria-hidden="true">{{ stepLabel(2) }}</span>
            <h2 class="retail-flow__section-title">{{ t("checkout.address") }}</h2>
          </header>
          <p class="retail-flow__section-lead">{{ t("checkout.domesticDeliveryNote") }}</p>
          <div class="grid gap-3 mb-4 text-sm">
            <label v-if="addresses.length">{{ t("commerce.saved") }}
              <select v-model="selection" class="field" @change="applyAddress">
                <option value="">—</option>
                <option v-for="a in addresses" :key="a.id" :value="a.id">{{ a.label }} · {{ a.city }} · {{ a.line1 }}</option>
              </select>
            </label>
            <label><input type="checkbox" v-model="different"/> {{ t("commerce.recipient") }}</label>
            <template v-if="different">
              <label>{{ t("account.fullName") }}<input v-model="recipient.name" class="field" required /></label>
              <label>{{ t("checkout.phone") }}<input v-model="recipient.phone" class="field" required /></label>
            </template>
            <label><input type="checkbox" v-model="saveAddress" /> {{ t("commerce.saveAddress") }}</label>
          </div>
          <div class="retail-flow__fields">
            <LocationFields v-model:country="form.country" v-model:province="form.province" v-model:city="form.city" domestic-only />
            <p v-if="fieldErrors.province" id="checkout-field-province" class="retail-flow__field-error retail-flow__field-error--block">{{ fieldErrors.province }}</p>
            <p v-if="fieldErrors.city" id="checkout-field-city" class="retail-flow__field-error retail-flow__field-error--block">{{ fieldErrors.city }}</p>
            <label class="retail-flow__field retail-flow__field--wide" :class="{ 'retail-flow__field--error': fieldErrors.line1 }">
              {{ t("checkout.exactAddress") }}
              <input id="checkout-field-line1" v-model="form.line1" :class="fieldClass('line1')" :placeholder="t('checkout.line1')" autocomplete="street-address" :disabled="!!pendingOrder" :aria-invalid="!!fieldErrors.line1" />
              <span v-if="fieldErrors.line1" class="retail-flow__field-error">{{ fieldErrors.line1 }}</span>
            </label>
            <label class="retail-flow__field retail-flow__field--wide" :class="{ 'retail-flow__field--error': fieldErrors.postal_code }">
              {{ t("checkout.postal") }}
              <input id="checkout-field-postal_code" v-model="form.postal_code" :class="fieldClass('postal_code')" autocomplete="postal-code" inputmode="numeric" :placeholder="t('checkout.postal')" :disabled="!!pendingOrder" :aria-invalid="!!fieldErrors.postal_code" />
              <span v-if="fieldErrors.postal_code" class="retail-flow__field-error">{{ fieldErrors.postal_code }}</span>
            </label>
            <label class="retail-flow__field retail-flow__field--wide">
              {{ t("checkout.notes") }}
              <textarea v-model="form.notes" class="field" rows="2" :placeholder="t('checkout.notesPlaceholder')" :disabled="!!pendingOrder" />
            </label>
          </div>
        </section>

        <section class="retail-flow__section retail-flow__section--step retail-flow__section--last">
          <header class="retail-flow__step-head">
            <span class="retail-flow__step-badge" aria-hidden="true">{{ stepLabel(3) }}</span>
            <h2 class="retail-flow__section-title">{{ t("checkout.paymentInfo") }}</h2>
          </header>
          <p class="retail-flow__steps">{{ t("checkout.paymentStepsCheckoutOnly") }}</p>
          <label class="block mb-4">{{ t("cart.shipping") }}
            <select v-model="shipping" class="field" required name="shipping" :disabled="submitting" @change="chooseShipping">
              <option value="" disabled>{{ t("cart.shipping") }}</option>
              <option v-for="m in availableMethods" :key="m.code" :value="m.code">{{ m.title }} · {{ m.min_days }}–{{ m.max_days }} {{ t("trade.days") }}</option>
            </select>
          </label>
          <BankCardPanel
            v-if="bank?.card_number && quote?.shipping"
            :holder="bank.holder"
            :card-number="bank.card_number"
            :sheba="bank.sheba"
            test-id="checkout-card-number"
          />
        </section>
      </div>

      <aside class="retail-flow__checkout-aside">
        <section v-if="items.length && quote" class="retail-flow__summary retail-flow__summary--checkout">
          <h2 class="retail-flow__summary-title">{{ t("checkout.orderSummary") }}</h2>
          <ul class="retail-flow__checkout-items">
            <li v-for="(item, i) in items" :key="i" class="retail-flow__checkout-item">
              <img src="/media/product/baklava-hero.jpg.webp" alt="" width="56" height="56" class="retail-flow__checkout-thumb" />
              <div class="retail-flow__checkout-item-body">
                <p class="retail-flow__checkout-item-name">{{ t("brand.product") }}</p>
                <template v-if="lineSummary(item)">
                  <p class="retail-flow__checkout-item-meta">
                    {{ formatWeight(lineSummary(item)!.weightG) }}
                    · {{ t("cart.packQuantity") }}: {{ lineSummary(item)!.packQty }}
                  </p>
                  <p class="retail-flow__checkout-item-meta">{{ t(`packaging.${item.packaging_code}`) }}</p>
                  <p class="retail-flow__checkout-item-total font-display">{{ formatMoney(lineSummary(item)!.lineTotal, quote?.currency) }}</p>
                </template>
              </div>
            </li>
          </ul>
          <dl class="retail-flow__summary-rows">
            <div class="retail-flow__summary-row">
              <dt>{{ t("cart.subtotal") }}</dt>
              <dd>{{ formatMoney(quote.subtotal, quote.currency) }}</dd>
            </div>
            <div class="retail-flow__summary-row">
              <dt>{{ t("cart.shipping") }}</dt>
              <dd>{{ formatMoney(quote.shipping_cost, quote.currency) }}</dd>
            </div>
          </dl>
          <div class="retail-flow__summary-total">
            <span>{{ t("cart.payable") }}</span>
            <span class="font-display">{{ formatMoney(quote.total, quote.currency) }}</span>
          </div>
        </section>

        <section id="checkout-receipt" class="retail-flow__receipt-panel" :class="{ 'retail-flow__receipt-panel--error': receiptRequiredError || receiptPickerError }">
          <h2 class="retail-flow__section-title">{{ t("checkout.uploadReceiptTitle") }} <span class="retail-flow__required-mark">*</span></h2>
          <CopyValue v-if="quote?.shipping" :value="String(Number(quote.total))" :label="t('receiving.copy')" />
          <label>{{ t("receiving.date") }}<input class="field" type="date" v-model="paidOn" name="paid_on" required /></label>
          <label>{{ t("trade.amount") }} · IRR<input class="field" type="number" min="1" v-model.number="declaredAmount" name="declared_amount" required /></label>
          <label>{{ t("trade.reference") }}<input v-model="reference" name="reference" class="field" dir="ltr" required maxlength="80" /></label>
          <p class="retail-flow__receipt-hint">{{ t("checkout.receiptRequiredHint") }}</p>
          <label class="retail-flow__upload" :class="{ 'retail-flow__upload--busy': receiptPicking || submitting }">
            <span class="btn btn-ghost w-full">{{ receiptFile ? t("checkout.replaceReceipt") : t("checkout.chooseReceipt") }}</span>
            <input
              type="file"
              accept="image/jpeg,image/png,image/webp,.pdf,application/pdf"
              class="sr-only"
              data-testid="checkout-receipt-input"
              :disabled="submitting"
              @change="onReceiptPick"
            />
          </label>
          <p v-if="receiptPicking" class="retail-flow__receipt-status" role="status">{{ t("checkout.receiptReading") }}</p>
          <p v-else-if="uploadPhase === 'uploading'" class="retail-flow__receipt-status" role="status" aria-live="polite">
            <span class="retail-flow__receipt-spinner" aria-hidden="true" />
            {{ t("checkout.uploadingReceipt") }}
          </p>
          <p v-else-if="uploadPhase === 'creating'" class="retail-flow__receipt-status" role="status" aria-live="polite">
            <span class="retail-flow__receipt-spinner" aria-hidden="true" />
            {{ t("checkout.creatingOrder") }}
          </p>
          <div v-if="receiptFile" class="retail-flow__receipt-selected">
            <div v-if="receiptPreview" class="retail-flow__receipt-preview">
              <img
                :src="receiptPreview"
                :alt="receiptDisplayName"
                class="retail-flow__receipt-preview-img"
                data-testid="checkout-receipt-preview"
              />
              <p class="retail-flow__receipt-filename retail-flow__receipt-filename--under-preview">{{ receiptDisplayName }}</p>
            </div>
            <p v-else class="retail-flow__receipt-file-row" data-testid="checkout-receipt-filename">
              <span v-if="receiptIsPdf" class="retail-flow__receipt-badge" aria-hidden="true">PDF</span>
              <span v-else class="retail-flow__receipt-badge retail-flow__receipt-badge--file" aria-hidden="true">FILE</span>
              <span class="retail-flow__receipt-filename">{{ receiptDisplayName }}</span>
            </p>
          </div>
          <button v-if="receiptFile" type="button" class="retail-flow__receipt-remove" @click="clearReceipt">
            {{ t("checkout.removeReceipt") }}
          </button>
          <p v-if="receiptPickerError" class="retail-flow__field-error" role="alert">{{ receiptPickerError }}</p>
          <p v-if="receiptRequiredError" class="retail-flow__field-error" role="alert">{{ receiptRequiredError }}</p>
        </section>

        <p v-if="error" class="retail-flow__form-error retail-flow__form-error--block" role="alert">{{ error }}</p>
        <TermsConsent v-model="accepted" />
        <button type="submit" class="btn btn-primary w-full retail-flow__submit-order" :disabled="submitting || !quote?.shipping || !bank?.card_number || !shipping">
          {{ submitLabel }}
        </button>
        <WhatsAppButton context="retail" />
      </aside>
    </form>
  </div>
</template>
