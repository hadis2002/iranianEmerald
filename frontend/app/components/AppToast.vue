<script setup lang="ts">
const { toast, clear } = useToast()
</script>

<template>
  <p
    v-if="toast"
    class="app-toast fixed bottom-[max(1.25rem,env(safe-area-inset-bottom))] left-1/2 z-[80] max-w-[min(90vw,28rem)] -translate-x-1/2 rounded-full px-5 py-3 text-center text-sm shadow-soft"
    :data-kind="toast.kind"
    :role="toast.kind === 'err' ? 'alert' : 'status'"
    aria-live="polite"
    @click="clear"
  >
    {{ toast.message }}
  </p>
</template>
