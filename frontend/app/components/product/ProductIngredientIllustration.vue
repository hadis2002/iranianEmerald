<script setup lang="ts">
/** Monochrome gold ingredient line art for the product page (decorative). */
withDefaults(
  defineProps<{
    ingredient:
      | "yufka"
      | "pistachio"
      | "almond"
      | "butter"
      | "sugar"
      | "rosewater"
      | "cardamom"
      | "saffron"
      | string
  }>(),
  {},
)
</script>

<template>
  <svg
    class="product-ingredient-art"
    xmlns="http://www.w3.org/2000/svg"
    viewBox="0 0 96 96"
    fill="none"
    aria-hidden="true"
    focusable="false"
  >
    <g
      stroke="currentColor"
      stroke-width="1.15"
      stroke-linecap="round"
      stroke-linejoin="round"
      fill="currentColor"
    >
      <!-- Yufka: layered sheets -->
      <g v-if="ingredient === 'yufka'" fill-opacity="0.08">
        <path d="M16 54h64l-5 10H21z" />
        <path d="M18 46h60l-4 8H22z" />
        <path d="M20 38h56l-3 8H23z" />
        <path d="M22 30h52l-2 8H24z" />
        <path d="M14 58c12-4 26-6 38-6s26 2 38 6" fill="none" opacity="0.45" />
      </g>

      <!-- Pistachio powder bowl -->
      <g v-else-if="ingredient === 'pistachio'" fill-opacity="0.1">
        <path d="M26 56c0-14 10-22 22-22s22 8 22 22v12H26z" />
        <ellipse cx="48" cy="48" rx="16" ry="5" fill-opacity="0.18" />
        <ellipse cx="40" cy="38" rx="3.5" ry="4.5" fill-opacity="0.14" />
        <ellipse cx="52" cy="36" rx="3" ry="4" fill-opacity="0.14" />
        <path d="M44 32c0-2 2-3.5 4-3.5s4 1.5 4 3.5" fill="none" />
      </g>

      <!-- Almonds -->
      <g v-else-if="ingredient === 'almond'" fill-opacity="0.12">
        <path d="M32 28c-6 4-10 14-10 22 0 8 4 16 10 20 6-4 10-12 10-20 0-8-4-18-10-22z" />
        <path d="M36 34c-2 6-3 12-3 18 0 4 1 8 3 11" fill="none" opacity="0.5" />
        <path d="M56 32c-5 5-8 13-8 20 0 7 3 14 8 18 5-4 8-11 8-18 0-7-3-15-8-20z" />
      </g>

      <!-- Butter block + curl -->
      <g v-else-if="ingredient === 'butter'" fill-opacity="0.14">
        <rect x="22" y="46" width="52" height="26" rx="3.5" />
        <path d="M22 56h52" fill="none" opacity="0.45" />
        <path
          d="M58 36c7-2 12 2 11 9-5 2-10 1-12-3 0-2 0.5-4 1-6z"
          fill-opacity="0.2"
        />
        <path d="M59 34c2.5 3.5 3.5 7 2 11" fill="none" opacity="0.55" />
      </g>

      <!-- Sugar bowl -->
      <g v-else-if="ingredient === 'sugar'" fill-opacity="0.1">
        <path d="M30 54h36l-5 20H35z" />
        <ellipse cx="48" cy="54" rx="20" ry="4.5" fill-opacity="0.16" />
        <circle cx="38" cy="42" r="2" fill-opacity="0.2" />
        <circle cx="48" cy="38" r="2.2" fill-opacity="0.22" />
        <circle cx="56" cy="42" r="1.8" fill-opacity="0.18" />
      </g>

      <!-- Rose + rosewater bottle -->
      <g v-else-if="ingredient === 'rosewater'" fill-opacity="0.1">
        <circle cx="44" cy="30" r="5.5" fill-opacity="0.16" />
        <path
          d="M44 36c-6-1-10 4-10 11 0 5 3 9 8 11 5-2 8-6 8-11 0-7-4-12-10-11"
          fill-opacity="0.12"
        />
        <rect x="58" y="50" width="12" height="24" rx="2" fill-opacity="0.14" />
        <rect x="60" y="46" width="8" height="5" rx="1" fill-opacity="0.12" />
        <path d="M62 58v10" fill="none" opacity="0.4" />
      </g>

      <!-- Cardamom pods -->
      <g v-else-if="ingredient === 'cardamom'" fill-opacity="0.12">
        <ellipse cx="38" cy="50" rx="9" ry="15" />
        <path d="M38 35v30" fill="none" opacity="0.45" />
        <ellipse cx="58" cy="52" rx="9" ry="15" />
        <path d="M58 37v30" fill="none" opacity="0.45" />
        <path d="M48 28v-5M46 25h4" fill="none" />
      </g>

      <!-- Saffron threads -->
      <g v-else-if="ingredient === 'saffron'" fill="none">
        <circle cx="48" cy="28" r="4.5" fill="currentColor" fill-opacity="0.15" />
        <path d="M48 33v7" stroke-width="1.2" />
        <path d="M36 44c2 6 4 14 4 22M48 42c0 8 2 16 2 24M60 44c-2 6-4 14-4 22" stroke-width="1.25" />
        <path d="M38 48c1 4 2 8 2 12M58 48c-1 4-2 8-2 12" stroke-width="1" opacity="0.75" />
      </g>

      <circle v-else cx="48" cy="48" r="14" fill-opacity="0.08" />
    </g>
  </svg>
</template>
