<script setup lang="ts">
defineProps<{ src: string; alt: string; class?: string }>()
</script>

<template>
  <div class="overflow-hidden bg-[var(--bg-soft)]" :class="$attrs.class">
    <img :src="src" :alt="alt" loading="lazy" class="h-full w-full object-cover" />
  </div>
</template>
