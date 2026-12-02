<script setup lang="ts">
definePageMeta({ layout: "auth" })
await navigateTo(useLocalePath()("/login"), { redirectCode: 301, replace: true })
</script>
<template><span /></template>
