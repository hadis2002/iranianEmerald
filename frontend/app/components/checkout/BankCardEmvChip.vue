<script setup lang="ts">
const uid = useId()
const gradId = `bank-emv-${uid}`
</script>

<template>
  <svg
    class="bank-card-panel__chip-svg"
    viewBox="0 0 52 40"
    width="52"
    height="40"
    aria-hidden="true"
    focusable="false"
  >
    <defs>
      <linearGradient :id="gradId" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#e8dcc0" />
        <stop offset="42%" stop-color="#c9b078" />
        <stop offset="100%" stop-color="#9a7f4a" />
      </linearGradient>
    </defs>
    <rect width="52" height="40" rx="5.5" :fill="`url(#${gradId})`" />
    <rect x="1.5" y="1.5" width="49" height="37" rx="4.5" fill="none" stroke="#5c4a2e" stroke-opacity="0.28" />
    <rect x="6" y="8" width="18" height="14" rx="2" fill="none" stroke="#5c4a2e" stroke-opacity="0.22" />
    <rect x="28" y="8" width="18" height="14" rx="2" fill="none" stroke="#5c4a2e" stroke-opacity="0.22" />
    <path d="M6 15h18M15 8v14" stroke="#5c4a2e" stroke-opacity="0.18" stroke-width="0.75" />
    <path d="M28 15h18M37 8v14" stroke="#5c4a2e" stroke-opacity="0.18" stroke-width="0.75" />
    <rect x="6" y="24" width="40" height="8" rx="1.5" fill="#5c4a2e" fill-opacity="0.08" />
    <path d="M6 28h40" stroke="#5c4a2e" stroke-opacity="0.14" stroke-width="0.65" />
  </svg>
</template>
