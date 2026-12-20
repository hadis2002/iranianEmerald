<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { rows, loading, q, page, paged, totalPages, load, run, askConfirm, acceptConfirm, confirm, request } = useAdminPage<any>("/api/v1/admin/customers")

const history = ref<any>()
const selected = ref("")
const offset = ref(0)
async function details(id:string, start=0) {
  await run(async () => {
    history.value = await request("/api/v1/admin/customers/"+id+"/history",{query:{offset:String(start)}})
    selected.value = id
    offset.value = start
  })
}
async function toggle(user: any) {
  askConfirm(t("admin.confirmDeactivate"), user.email, async () => {
    await run(async () => {
      await request(`/api/v1/admin/users/${user.id}`, { method: "PATCH", body: { is_active: !user.is_active } })
      await load("/api/v1/admin/customers")
    }, "admin.updated")
  })
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.customers') }}</h1>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <p v-if="!loading && !paged.length" class="mt-6 text-sm text-[var(--muted)]">{{ t('admin.empty') }}</p>
    <ul class="mt-6 space-y-2">
      <li v-for="c in paged" :key="c.id" class="card flex flex-col gap-3 p-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p>{{ c.email }} · {{ c.first_name }} {{ c.last_name }}</p>
          <p class="text-xs text-[var(--muted)]">{{ c.is_active ? t('status.active') : t('status.inactive') }}</p>
        </div>
        <button class="btn btn-ghost" @click="details(c.id)">{{ t("commerce.history") }}</button>
        <button class="btn btn-ghost shrink-0" @click="toggle(c)">{{ c.is_active ? t('actions.deactivate') : t('actions.activate') }}</button>
      </li>
    </ul>
    <AdminDialog :open="!!history" :title="t('commerce.business')" @close="history=null">
      <div v-if="history" class="space-y-4 break-words">
        <p>{{ t('commerce.'+history.business.entity) }} · {{ t('commerce.'+history.business.activity) }} · {{ history.business.company }} {{ history.business.representative }} {{ history.business.description }}</p>
        <p v-for="(a,i) in history.addresses" :key="i">{{ a.label }} · {{ a.full_name }} · {{ a.country }} {{ a.city }} {{ a.line1 }} {{ a.postal_code }}</p>
        <p v-for="o in history.orders.slice(0,20)" :key="o.order_number">{{ o.order_number }} · {{ t('status.'+o.status) }} · {{ o.total }} {{ o.currency }}</p>
        <button :disabled="!offset" class="btn btn-ghost" @click="details(selected,offset-20)">{{ t("actions.previous") }}</button>
        <button :disabled="history.orders.length<21" class="btn btn-ghost" @click="details(selected,offset+20)">{{ t("actions.next") }}</button>
      </div>
    </AdminDialog>
    <AdminPager v-model="page" :total-pages="totalPages" />
    <AdminConfirm :open="confirm.open" :title="confirm.title" :body="confirm.body" @cancel="confirm.open = false" @confirm="acceptConfirm()" />
  </div>
</template>
