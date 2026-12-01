import type { NuxtApp } from "#app"
import { initClientCart } from "~/composables/useCart"

export default defineNuxtPlugin((nuxtApp: NuxtApp) => {
  const { bootstrapAuth } = useAuth()
  if (import.meta.client) {
    void bootstrapAuth()
  }
  nuxtApp.hook("app:mounted", () => {
    initClientCart()
  })
})
