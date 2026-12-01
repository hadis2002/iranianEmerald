export type CheckoutFormShape = {
  first_name: string
  last_name: string
  email: string
  phone: string
  province: string
  city: string
  postal_code: string
  line1: string
}

export function useCheckoutValidation() {
  const { t } = useI18n()
  const fieldErrors = reactive<Record<string, string>>({})
  const receiptRequiredError = ref("")

  function clearErrors() {
    for (const key of Object.keys(fieldErrors)) delete fieldErrors[key]
    receiptRequiredError.value = ""
  }

  function setError(field: string, message: string) {
    fieldErrors[field] = message
  }

  function validateForm(form: CheckoutFormShape, hasReceipt: boolean): boolean {
    clearErrors()
    let ok = true

    if (!form.first_name.trim()) {
      setError("first_name", t("checkout.validationRequired"))
      ok = false
    }
    if (!form.last_name.trim()) {
      setError("last_name", t("checkout.validationRequired"))
      ok = false
    }
    const email = form.email.trim()
    if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      setError("email", t("checkout.validationEmail"))
      ok = false
    }
    const phone = form.phone.replace(/\s/g, "")
    if (!phone || phone.length < 10) {
      setError("phone", t("checkout.validationPhone"))
      ok = false
    }
    if (!form.province) {
      setError("province", t("checkout.validationProvince"))
      ok = false
    }
    if (!form.city) {
      setError("city", t("checkout.validationCity"))
      ok = false
    }
    if (!form.line1.trim()) {
      setError("line1", t("checkout.validationAddress"))
      ok = false
    }
    const postal = form.postal_code.replace(/\s/g, "")
    if (!postal || !/^\d{5,10}$/.test(postal)) {
      setError("postal_code", t("checkout.validationPostal"))
      ok = false
    }
    if (!hasReceipt) {
      receiptRequiredError.value = t("checkout.receiptRequired")
      ok = false
    }

    return ok
  }

  function firstInvalidFieldId(): string | null {
    const order = ["first_name", "last_name", "email", "phone", "province", "city", "line1", "postal_code", "receipt"]
    for (const field of order) {
      if (field === "receipt" && receiptRequiredError.value) return "checkout-receipt"
      if (fieldErrors[field]) return `checkout-field-${field}`
    }
    return null
  }

  return { fieldErrors, receiptRequiredError, validateForm, clearErrors, firstInvalidFieldId }
}
