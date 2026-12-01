<script setup lang="ts">
defineProps<{ label: string }>()
</script>

<template>
  <p class="auth-divider" role="separator">
    <span>{{ label }}</span>
  </p>
</template>
