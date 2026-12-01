<script setup lang="ts">

import BankCardEmvChip from "~/components/checkout/BankCardEmvChip.vue"



const props = defineProps<{

  holder: string

  cardNumber: string

  sheba?: string

  testId?: string

}>()



const { t } = useI18n()

const copied = ref(false)

const copyFailed = ref(false)



const digits = computed(() => String(props.cardNumber || "").replace(/\D/g, ""))



const grouped = computed(() => {

  const d = digits.value

  if (!d) return "—"

  return d.replace(/(\d{4})(?=\d)/g, "$1 ").trim()

})



const shebaDisplay = computed(() => {

  const raw = String(props.sheba || "").trim()

  if (!raw) return ""

  return raw.toUpperCase()

})



const shebaGrouped = computed(() => {

  const s = shebaDisplay.value.replace(/\s/g, "")

  if (!s) return ""

  if (s.length <= 4) return s

  return s.replace(/(.{4})/g, "$1 ").trim()

})



async function copyCard() {

  if (!digits.value) return

  copyFailed.value = false

  try {

    await navigator.clipboard.writeText(digits.value)

    copied.value = true

    setTimeout(() => {

      copied.value = false

    }, 2200)

  } catch {

    copyFailed.value = true

    setTimeout(() => {

      copyFailed.value = false

    }, 3200)

  }

}

</script>



<template>

  <div class="bank-card-panel">

    <article class="bank-card-panel__card" data-testid="bank-card-visual">

      <div class="bank-card-panel__backdrop" aria-hidden="true">

        <svg class="bank-card-panel__motif" viewBox="0 0 400 250" preserveAspectRatio="xMaxYMin slice">

          <path

            d="M320 20c40 35 55 90 25 130-18 24-48 38-78 32 50-8 88-52 95-98 5-35-10-58-42-64z"

            fill="currentColor"

            opacity="0.07"

          />

          <path

            d="M280 180c-30 22-68 18-92-8 28 12 58 8 78-14 14-16 18-38 14-58 22 28 18 62-0 80z"

            fill="currentColor"

            opacity="0.05"

          />

        </svg>

      </div>



      <div class="bank-card-panel__chip-slot" aria-hidden="true">

        <BankCardEmvChip />

      </div>



      <div class="bank-card-panel__content">

        <header class="bank-card-panel__header">

          <div class="bank-card-panel__identity">

            <img src="/brand-mark.svg" alt="" width="28" height="28" class="bank-card-panel__logo" />

            <span class="bank-card-panel__brand-name font-display">{{ t("brand.name") }}</span>

          </div>

        </header>



        <div class="bank-card-panel__pan">

          <p class="bank-card-panel__label bank-card-panel__label--pan">{{ t("checkout.cardNumber") }}</p>

          <p

            class="bank-card-panel__number font-display"

            dir="ltr"

            :data-testid="testId || 'checkout-card-number'"

          >

            {{ grouped }}

          </p>

        </div>



        <footer class="bank-card-panel__footer">

          <div class="bank-card-panel__holder-block">

            <p class="bank-card-panel__label">{{ t("checkout.bankHolder") }}</p>

            <p class="bank-card-panel__holder" dir="auto">{{ holder }}</p>

          </div>

          <div v-if="shebaDisplay" class="bank-card-panel__iban-block">

            <p class="bank-card-panel__label bank-card-panel__label--iban">{{ t("checkout.bankSheba") }}</p>

            <p class="bank-card-panel__iban" dir="ltr">{{ shebaGrouped || shebaDisplay }}</p>

          </div>

        </footer>

      </div>

    </article>



    <button

      type="button"

      class="bank-card-panel__copy"

      :class="{ 'bank-card-panel__copy--done': copied }"

      :disabled="!digits"

      @click="copyCard"

    >

      {{ copied ? t("actions.copied") : t("checkout.copyCard") }}

    </button>

    <p v-if="copyFailed" class="bank-card-panel__copy-fail" role="alert">{{ t("checkout.copyCardFailed") }}</p>

  </div>

</template>

