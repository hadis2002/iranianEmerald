import { defineNuxtConfig } from "nuxt/config";

export default defineNuxtConfig({
  compatibilityDate: "2026-09-01",
  ssr: true,
  routeRules: Object.fromEntries(
    ["", "/en", "/ar", "/tr"].flatMap(prefix =>
      ["/admin", "/admin/**", "/cart", "/checkout", "/checkout/**", "/orders", "/orders/**",
       "/login", "/register", "/forgot-password", "/reset-password", "/auth/**",
       "/wholesale/request", "/export/request", "/wholesale/quotes", "/export/quotes",
       "/tickets", "/tickets/**", "/account", "/notifications", "/agreement/**", "/invoices/**", "/packing/**", "/negotiations/**"]
        .map(path => [prefix + path, {
          ssr: ["/login", "/register", "/forgot-password", "/reset-password"].includes(path),
          headers: { "cache-control": "private, no-store", "x-robots-tag": "noindex, nofollow" },
        }]),
    ),
  ),
  css: ["~/assets/css/main.css", "~/assets/css/auth-ui.css"],
  modules: ["@nuxtjs/i18n", "@nuxtjs/color-mode"],
  postcss: { plugins: { tailwindcss: {}, autoprefixer: {} } },
  colorMode: {
    classSuffix: "",
    preference: "system",
    fallback: "light",
    storageKey: "damghan-theme",
  },
  i18n: {
    defaultLocale: "fa",
    fallbackLocale: "fa",
    strategy: "prefix_except_default",
    langDir: "locales",
    bundle: { optimizeTranslationDirective: false },
    detectBrowserLanguage: false,
    locales: [
      { code: "fa", language: "fa-IR", name: "فارسی", dir: "rtl", file: "fa.ts" },
      { code: "en", language: "en-US", name: "English", dir: "ltr", file: "en.ts" },
      { code: "ar", language: "ar", name: "العربية", dir: "rtl", file: "ar.ts" },
      { code: "tr", language: "tr-TR", name: "Türkçe", dir: "ltr", file: "tr.ts" },
    ],
  },
  runtimeConfig: {
    apiBase: "",
    public: {
      qaMode:false,
      voicePreviewUrl:'',
        apiBase: process.env.NUXT_PUBLIC_API_BASE || "http://localhost:8000",
      siteUrl: process.env.NUXT_PUBLIC_SITE_URL || "http://localhost:3000",
    },
  },
  app: {
    head: {
      titleTemplate: "%s",
      meta: [
        { name: "viewport", content: "width=device-width, initial-scale=1, viewport-fit=cover" },
        { name: "theme-color", content: "#6E3A42" },
      ],
      link: [
        { rel: "icon", type: "image/svg+xml", href: "/brand-mark.svg" },
        {
          rel: "stylesheet",
          href: "/fonts/fonts.css",
        },
      ],
    },
    pageTransition: { name: "page", mode: "out-in" },
  },
  nitro: {
    compressPublicAssets: true,
  },
});
