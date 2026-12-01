export default defineNuxtRouteMiddleware(async (to) => {
  if (import.meta.server) return
  const path = to.path.replace(/^\/(en|ar|tr)(?=\/|$)/, "") || "/"
  if (!path.startsWith("/admin")) return
  const { user, loadMe } = useAuth()
  if (!user.value) await loadMe()
  if (!user.value || user.value.role !== "admin") {
    return navigateTo(useLocalePath()("/login"))
  }
})
