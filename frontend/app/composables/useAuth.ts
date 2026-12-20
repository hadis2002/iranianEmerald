let bootstrapInFlight: Promise<void> | null = null
let refreshInFlight: Promise<boolean> | null = null

export function useAuth() {
  const config = useRuntimeConfig()
  const { request, token } = useApi()
  const user = useState<any>("auth-user", () => null)
  const authStatus = useState<"booting" | "guest" | "user">("auth-status", () => "booting")

  async function tryRefreshSession(): Promise<boolean> {
    if (!import.meta.client) return false
    if (refreshInFlight) return refreshInFlight
    refreshInFlight = (async () => {
      try {
        const data: any = await $fetch(`${config.public.apiBase}/api/v1/auth/refresh`, {
          method: "POST",
          credentials: "include",
        })
        if (!data?.access_token) return false
        token.value = data.access_token
        localStorage.setItem("damghan-access", data.access_token)
        return true
      } catch {
        return false
      } finally {
        refreshInFlight = null
      }
    })()
    return refreshInFlight
  }

  function bootstrapAuth() {
    if (!import.meta.client) return Promise.resolve()
    bootstrapInFlight ??= restoreSession().finally(() => { bootstrapInFlight = null })
    return bootstrapInFlight
  }

  async function restoreSession() {
    if (!import.meta.client) return
    if (!user.value) authStatus.value = "booting"
    if (!token.value) token.value = localStorage.getItem("damghan-access")

    async function fetchMe() {
      user.value = await request("/api/v1/auth/me")
      authStatus.value = "user"
    }

    try {
      if (!token.value) {
        const refreshed = await tryRefreshSession()
        if (!refreshed) {
          user.value = null
          authStatus.value = "guest"
          return
        }
      }
      await fetchMe()
    } catch (err: any) {
      const unauthorized = err?.status === 401 || err?.code === "unauthorized"
      if (unauthorized && (await tryRefreshSession())) {
        try {
          await fetchMe()
          return
        } catch {
          /* fall through */
        }
      }
      token.value = null
      user.value = null
      localStorage.removeItem("damghan-access")
      authStatus.value = "guest"
    }
  }

  async function loginWithGoogle(locale = "fa", linkToken?: string) {
    if (!import.meta.client) return
    const loc = String(locale || "fa").split("-")[0]
    const base = String(config.public.apiBase || "").replace(/\/$/, "")
    const params = new URLSearchParams({ locale: loc })
    if (linkToken) params.set("link_token", linkToken)
    const url = `${base}/api/v1/auth/google/start?${params.toString()}`
    window.location.assign(url)
  }

  async function completeGoogleExchange(code: string) {
    const data: any = await request("/api/v1/auth/google/exchange", { method: "POST", body: { code } })
    token.value = data.access_token
    user.value = data.user
    authStatus.value = "user"
    if (import.meta.client) localStorage.setItem("damghan-access", data.access_token)
    return data
  }

  async function login(email: string, password: string) {
    const data: any = await request("/api/v1/auth/login", { method: "POST", body: { email, password } })
    token.value = data.access_token
    user.value = data.user
    authStatus.value = "user"
    if (import.meta.client) localStorage.setItem("damghan-access", data.access_token)
    return data
  }

  async function register(payload: Record<string, string>) {
    const data: any = await request("/api/v1/auth/register", { method: "POST", body: payload })
    token.value = data.access_token
    user.value = data.user
    authStatus.value = "user"
    if (import.meta.client) localStorage.setItem("damghan-access", data.access_token)
    return data
  }

  async function requestOtp(destination: string, channel: "email" | "phone" = "email", purpose: "sign_in" | "link_identity" = "sign_in", locale = "fa") {
    return await request<any>("/api/v1/auth/otp/request", {
      method: "POST",
      body: { destination, channel, purpose, locale },
    })
  }

  async function verifyOtp(challengeId: string, code: string) {
    const data: any = await request("/api/v1/auth/otp/verify", {
      method: "POST",
      body: { challenge_id: challengeId, code },
    })
    if (data?.status === "authenticated" && data.tokens?.access_token) {
      token.value = data.tokens.access_token
      user.value = data.tokens.user
      authStatus.value = "user"
      if (import.meta.client) localStorage.setItem("damghan-access", data.tokens.access_token)
    }
    return data
  }

  async function completeOtpProfile(registrationToken: string, profile: { first_name: string; last_name: string; locale: string }) {
    const data: any = await request("/api/v1/auth/otp/complete-profile", {
      method: "POST",
      body: { registration_token: registrationToken, ...profile },
    })
    token.value = data.access_token
    user.value = data.user
    authStatus.value = "user"
    if (import.meta.client) localStorage.setItem("damghan-access", data.access_token)
    return data
  }

  async function linkPendingIdentity(pendingToken: string) {
    const linked: any = await request("/api/v1/auth/identities/link", {
      method: "POST",
      body: { pending_token: pendingToken },
    })
    user.value = linked
    return linked
  }

  async function loadMe() {
    await bootstrapAuth()
  }

  async function logout() {
    authStatus.value = "booting"
    try {
      await $fetch(`${config.public.apiBase}/api/v1/auth/logout`, {
        method: "POST",
        credentials: "include",
        body: {},
      })
    } catch {
      /* still clear locally */
    }
    token.value = null
    user.value = null
    if (import.meta.client) {
      localStorage.removeItem("damghan-access")
      localStorage.removeItem("damghan-cart")
    }
    const { clear } = useCart()
    clear()
    authStatus.value = "guest"
    if (import.meta.client) {
      const localePath = useLocalePath()
      await navigateTo(localePath("/"))
    }
  }

  return {
    user,
    authStatus,
    login,
    register,
    loadMe,
    bootstrapAuth,
    tryRefreshSession,
    logout,
    loginWithGoogle,
    completeGoogleExchange,
    requestOtp,
    verifyOtp,
    completeOtpProfile,
    linkPendingIdentity,
  }
}
