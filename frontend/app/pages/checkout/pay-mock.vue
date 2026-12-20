<script setup lang="ts">
// Bookmarked URLs for the retired gateway cannot settle an order.
await navigateTo(useLocalePath()("/checkout/failed"), { replace: true })
</script>
