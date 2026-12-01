<script setup lang="ts">
const { t } = useI18n()
const page = defineModel<number>({ required: true })
defineProps<{ totalPages: number }>()
</script>

<template>
  <div v-if="totalPages > 1" class="mt-6 flex flex-wrap items-center justify-between gap-3 text-sm">
    <button class="btn btn-ghost" :disabled="page <= 1" @click="page = Math.max(1, page - 1)">{{ t('actions.previous') }}</button>
    <p>{{ t('admin.page') }} {{ page }} / {{ totalPages }}</p>
    <button class="btn btn-ghost" :disabled="page >= totalPages" @click="page = Math.min(totalPages, page + 1)">{{ t('actions.next') }}</button>
  </div>
</template>
