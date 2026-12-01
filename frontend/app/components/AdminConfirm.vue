<script setup lang="ts">
const { t } = useI18n()
defineProps<{ open: boolean; title: string; body: string }>()
const emit = defineEmits<{ confirm: []; cancel: [] }>()
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="admin-overlay" @click.self="emit('cancel')">
      <article class="card max-h-[90svh] w-full max-w-md overflow-y-auto p-6" role="dialog" aria-modal="true">
        <h2 class="font-display text-2xl">{{ title }}</h2>
        <p class="mt-3 text-sm text-[var(--muted)]">{{ body }}</p>
        <div class="mt-6 flex flex-wrap justify-end gap-2">
          <button type="button" class="btn btn-ghost" @click="emit('cancel')">{{ t('actions.cancel') }}</button>
          <button type="button" class="btn btn-primary" @click="emit('confirm')">{{ t('actions.confirm') }}</button>
        </div>
      </article>
    </div>
  </Teleport>
</template>
