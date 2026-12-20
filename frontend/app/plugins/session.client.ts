export default defineNuxtPlugin((nuxtApp) => {
  const { bootstrapAuth, authStatus } = useAuth()
  const { token } = useApi()
  token.value = localStorage.getItem("damghan-access")
  nuxtApp.hook("app:mounted", () => {
    if (authStatus.value === "booting") void bootstrapAuth()
  })
})
