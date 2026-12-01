<script setup lang="ts">
/** Thin-line editorial icons for product story (decorative, aria-hidden when used). */
withDefaults(
  defineProps<{
    name:
      | "pistachio"
      | "layers"
      | "aroma"
      | "diamond"
      | "luxury"
      | "yufka"
      | "almond"
      | "butter"
      | "sugar"
      | "rosewater"
      | "cardamom"
      | "saffron"
      | "ornament"
  }>(),
  {},
)
</script>

<template>
  <svg
    class="product-story-icon"
    xmlns="http://www.w3.org/2000/svg"
    viewBox="0 0 32 32"
    fill="none"
    stroke="currentColor"
    stroke-width="1.15"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    focusable="false"
  >
    <!-- pistachio nut -->
    <g v-if="name === 'pistachio'">
      <path d="M16 4c-6 2-9 7-9 12 0 5 4 9 9 12 5-3 9-7 9-12 0-5-3-10-9-12z" />
      <path d="M16 8v16M12 14h8" opacity="0.55" />
    </g>
    <!-- pastry layers -->
    <g v-else-if="name === 'layers'">
      <path d="M4 10h24M6 16h20M8 22h16" />
      <path d="M4 10l4-4h16l4 4" opacity="0.5" />
    </g>
    <!-- aroma / steam -->
    <g v-else-if="name === 'aroma'">
      <path d="M10 22c0-4 2-6 2-10M16 22c0-5 2-8 2-12M22 22c0-4 2-6 2-10" />
      <circle cx="16" cy="24" r="2" fill="currentColor" stroke="none" opacity="0.35" />
    </g>
    <!-- diamond cut -->
    <g v-else-if="name === 'diamond'">
      <path d="M16 5 26 16 16 27 6 16z" />
      <path d="M6 16h20M16 5v22" opacity="0.4" />
    </g>
    <!-- luxury / eight-point star -->
    <g v-else-if="name === 'luxury'">
      <path d="M16 4 18 14h10l-8 6 3 10-7-5-7 5 3-10-8-6h10z" opacity="0.85" />
    </g>
    <!-- yufka sheet -->
    <g v-else-if="name === 'yufka'">
      <ellipse cx="16" cy="16" rx="11" ry="7" />
      <path d="M8 16h16" opacity="0.45" />
    </g>
    <!-- almond -->
    <g v-else-if="name === 'almond'">
      <path d="M16 6c-5 3-7 8-7 12 0 4 3 8 7 8s7-4 7-8c0-4-2-9-7-12z" />
    </g>
    <g v-else-if="name === 'butter'">
      <rect x="8" y="12" width="16" height="10" rx="2" />
      <path d="M8 16h16" opacity="0.45" />
    </g>
    <g v-else-if="name === 'sugar'">
      <path d="M10 22V12l6-4 6 4v10" />
      <path d="M13 22v-6h6v6" opacity="0.5" />
    </g>
    <g v-else-if="name === 'rosewater'">
      <path d="M16 26V14M16 14c-3-2-5-5-5-8a5 5 0 0 1 10 0c0 3-2 6-5 8z" />
    </g>
    <g v-else-if="name === 'cardamom'">
      <ellipse cx="16" cy="18" rx="6" ry="8" />
      <path d="M16 10v16" opacity="0.4" />
    </g>
    <g v-else-if="name === 'saffron'">
      <path d="M16 6v8" />
      <path d="M12 14c2 2 4 6 4 10M20 14c-2 2-4 6-4 10" />
      <circle cx="16" cy="6" r="2" fill="currentColor" stroke="none" opacity="0.5" />
    </g>
    <g v-else-if="name === 'ornament'">
      <path d="M4 16h24M16 4v24" opacity="0.35" />
      <circle cx="16" cy="16" r="3" />
      <path d="M16 7v4M16 21v4M7 16h4M21 16h4" opacity="0.5" />
    </g>
  </svg>
</template>
