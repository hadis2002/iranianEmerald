import type { Config } from "tailwindcss";

export default {
  darkMode: "class",
  content: [
    "./app/**/*.{vue,js,ts}",
    "./components/**/*.{vue,js,ts}",
    "./layouts/**/*.{vue,js,ts}",
    "./pages/**/*.{vue,js,ts}",
    "./plugins/**/*.{vue,js,ts}",
    "./i18n/**/*.json",
  ],
  theme: {
    extend: {
      colors: {
        cream: {
          50: "#FBFAF6",
          100: "#F6F0E6",
          200: "#EDE4D4",
          300: "#E0D2BC",
        },
        pistachio: {
          100: "#E4EDDC",
          300: "#B7C9A8",
          500: "#7E9270",
          700: "#536346",
        },
        rose: {
          200: "#E4D0CC",
          400: "#C9A8A4",
          700: "#6E3A42",
        },
        gold: {
          200: "#E6D7B8",
          400: "#C4A574",
          600: "#9A7A4A",
        },
        ink: {
          50: "#F3EBE0",
          100: "#E7D9C8",
          500: "#8A7666",
          800: "#4A3428",
          950: "#2C241E",
        },
        espresso: {
          900: "#16110E",
          800: "#221B16",
          700: "#2C241E",
          600: "#3A3028",
        },
      },
      fontFamily: {
        display: ["var(--font-display)"],
        sans: ["var(--font-sans)"],
        fa: ["Vazirmatn", "Tahoma", "sans-serif"],
      },
      boxShadow: {
        soft: "0 18px 50px -24px rgba(74, 52, 40, 0.35)",
        gold: "0 0 0 1px rgba(196, 165, 116, 0.35)",
      },
      backgroundImage: {
        grain: "url('/images/brand/grain.svg')",
      },
    },
  },
} satisfies Config;
