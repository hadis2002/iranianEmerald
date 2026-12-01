<script setup lang="ts">
const { t } = useI18n()
const q = defineModel<string>("q", { default: "" })
const props = defineProps<{
  createLabel?: string
  loading?: boolean
  onCreate?: () => void
}>()
const emit = defineEmits<{ create: [] }>()
function create() {
  props.onCreate?.()
  emit("create")
}
</script>

<template>
  <div class="mt-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
    <input v-model="q" class="field max-w-md" :placeholder="t('admin.search')" />
    <div class="flex flex-wrap items-center gap-2">
      <span v-if="loading" class="text-sm text-[var(--muted)]">{{ t('loading') }}</span>
      <button v-if="createLabel" type="button" class="btn btn-primary" data-testid="admin-create" @click="create">{{ createLabel }}</button>
    </div>
  </div>
</template>
