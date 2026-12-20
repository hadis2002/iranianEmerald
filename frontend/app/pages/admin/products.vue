<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const loc = useLocLabel()
const { rows, loading, q, load, run, request } = useAdminPage<any>()
onMounted(() => load("/api/v1/admin/products"))

async function save(row: any) {
  await run(async () => {
    await request(`/api/v1/admin/products/${row.slug}`, {
      method: "PATCH",
      body: {
        name_json: row.name_i18n,
        description_json: row.description_i18n,
        story_json: row.story_i18n,
        images: row.images,
        is_active: row.is_active,
      },
    })
  })
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.products') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <p v-if="!loading && !rows.length" class="mt-6 text-sm text-[var(--muted)]">{{ t('admin.empty') }}</p>
    <article v-for="row in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="row.id" class="card mt-4 space-y-3 p-5">
      <p class="font-medium">{{ row.slug }} · {{ row.sku }} · {{ loc(row.name_i18n) }}</p>
      <AdminLocaleFields v-model="row.name_i18n" required />
      <label class="block text-xs text-[var(--muted)]">{{ t('admin.body') }}</label>
      <AdminLocaleFields v-model="row.description_i18n" multiline />
      <p class="text-sm">{{ t("catalogEditor.story") }}</p>
      <AdminLocaleFields v-model="row.story_i18n" multiline />
      <fieldset>
        <legend>{{ t("catalogEditor.gallery") }}</legend>
        <div class="flex flex-wrap gap-3">
          <label v-for="image in row.available_images" :key="image" class="grid gap-1">
            <img width="92" height="75" :src="image.replace('/images/', '/media/') + '.thumb.webp'" :alt="image.split('/').pop()" />
            <span><input type="checkbox" v-model="row.images" :value="image" :disabled="row.images.length >= 4 && !row.images.includes(image)" />
              {{ row.images.includes(image) ? row.images.indexOf(image) + 1 : "" }}</span>
          </label>
        </div>
      </fieldset>
      <label class="flex items-center gap-2 text-sm">
        <input v-model="row.is_active" type="checkbox" />
        {{ t('admin.isActive') }}
      </label>
      <button class="btn btn-ghost" @click="save(row)">{{ t('actions.save') }}</button>
    </article>
  </div>
</template>
