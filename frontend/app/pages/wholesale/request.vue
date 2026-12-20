<script setup lang="ts">
const route = useRoute()
</script>
<template>
  <SalesRequest :kind="route.query.channel === 'retail' ? 'retail' : 'wholesale'" />
</template>
