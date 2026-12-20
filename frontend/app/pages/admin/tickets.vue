<script setup lang="ts">
definePageMeta({ layout: "admin" })
const { t } = useI18n()
const { formatDateTime } = useFormatDate()
const { rows, loading, q, load, run, request } = useAdminPage<any>()
const drafts = reactive<Record<string, string>>({})
const stickers = ["🍰", "🙏", "✅", "📦"]
const activeId = ref("inbox")
const { connected, last } = useTicketSocket(activeId)
onMounted(() => load("/api/v1/admin/tickets"))
watch(last, (payload) => {
  if (payload?.ticket) {
    rows.value = rows.value.map((tkt) => (tkt.id === payload.ticket.id ? payload.ticket : tkt))
  }
})

async function send(id: string, sticker?: string) {
  activeId.value = id
  const body = (drafts[id] || "").trim()
  if (!body && !sticker) return
  await run(async () => {
    const updated = await request(`/api/v1/admin/tickets/${id}/messages`, { method: "POST", body: { body, sticker } })
    rows.value = rows.value.map((tkt) => (tkt.id === id ? updated : tkt))
    drafts[id] = ""
  })
}
async function setStatus(id: string, status: string) {
  await run(async () => {
    const updated = await request(`/api/v1/admin/tickets/${id}/status`, { method: "POST", body: { status } })
    rows.value = rows.value.map((tkt) => (tkt.id === id ? updated : tkt))
  }, "admin.updated")
}
</script>

<template>
  <div>
    <h1 class="font-display text-4xl">{{ t('admin.tickets') }}</h1>
    <p class="mt-2 text-xs text-[var(--muted)]">{{ connected ? t('chat.live') : t('chat.offline') }}</p>
    <AdminToolbar v-model:q="q" :loading="loading" />
    <article v-for="ticket in rows.filter((r) => JSON.stringify(r).toLowerCase().includes(q.trim().toLowerCase()))" :key="ticket.id" class="card mt-4 overflow-hidden">
      <div class="border-b px-5 py-3" style="border-color: var(--line)">
        {{ ticket.ticket_number }} · {{ ticket.subject }} · {{ t(ticket.status === "declined" ? "workflow.declined" : `status.${ticket.status}`) }}
      </div>
      <div class="max-h-72 space-y-2 overflow-y-auto p-4">
        <p v-for="msg in ticket.messages || []" :key="msg.id" class="max-w-[90%] rounded-2xl px-3 py-2 text-sm" :class="msg.is_admin ? 'ms-auto bg-[var(--bg-soft)]' : 'bg-[var(--surface)]'">
          <span class="text-[10px] text-[var(--muted)]">{{ msg.is_admin ? t('admin.roleAdmin') : t('admin.roleCustomer') }} · {{ formatDateTime(msg.created_at) }}</span>
          <span v-if="msg.sticker" class="block text-2xl">{{ msg.sticker }}</span>
          <span v-else class="mt-1 block">{{ msg.body }}</span>
        </p>
      </div>
      <div class="flex flex-wrap gap-2 border-t p-3" style="border-color: var(--line)">
        <button v-for="s in stickers" :key="s" class="btn btn-ghost !px-2" @click="send(ticket.id, s)">{{ s }}</button>
        <textarea v-model="drafts[ticket.id]" class="field flex-1" :placeholder="t('admin.reply')" @focus="activeId = ticket.id" />
        <button class="btn btn-primary" @click="send(ticket.id)">{{ t('actions.send') }}</button>
        <button class="btn btn-ghost" @click="setStatus(ticket.id, 'declined')">{{ t("workflow.reject") }}</button>
        <button class="btn btn-ghost" @click="setStatus(ticket.id, 'resolved')">{{ t('status.resolved') }}</button>
      </div>
    </article>
  </div>
</template>
