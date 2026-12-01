<script setup lang="ts">
const { toast, clear } = useToast()
</script>

<template>
  <p
    v-if="toast"
    class="fixed bottom-[max(1.25rem,env(safe-area-inset-bottom))] left-1/2 z-[80] max-w-[min(90vw,28rem)] -translate-x-1/2 rounded-full px-5 py-3 text-center text-sm shadow-soft"
    :style="toast.kind === 'err'
      ? 'background: var(--accent); color: #fffdf8'
      : 'background: var(--surface); color: var(--text); border: 1px solid var(--line)'"
    role="status"
    @click="clear"
  >
    {{ toast.message }}
  </p>
</template>
