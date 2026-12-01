<script setup lang="ts">
defineProps<{ open: boolean; title: string }>()
const emit = defineEmits<{ close: [] }>()
const { t } = useI18n()
</script>

<template>
  <div v-if="open" class="admin-overlay" data-testid="admin-dialog-overlay" @click.self="emit('close')">
    <article class="card max-h-[90svh] w-full max-w-2xl overflow-y-auto p-6" role="dialog" aria-modal="true" data-testid="admin-dialog">
      <div class="flex items-start justify-between gap-3">
        <h2 class="font-display text-2xl">{{ title }}</h2>
        <button type="button" class="btn btn-ghost !px-3 !py-1" @click="emit('close')">{{ t('actions.close') }}</button>
      </div>
      <div class="mt-5">
        <slot />
      </div>
    </article>
  </div>
</template>
