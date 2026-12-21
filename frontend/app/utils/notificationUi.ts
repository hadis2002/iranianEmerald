export function localizeNotification(item: any, t: (key: string, params?: any) => string) {
  const params = { ...(item?.data || {}) }
  const rawText = `${item?.title || ""} ${item?.body || ""}`
  if (!params.ticket) params.ticket = rawText.match(/TK-[A-Z0-9-]+/i)?.[0] || ""
  if (!params.order) params.order = rawText.match(/DMG-[A-Z0-9-]+/i)?.[0] || ""
  if (params.status) {
    const statusKey = `status.${params.status}`
    const translated = t(statusKey)
    params.status = translated === statusKey ? params.status : translated
  }
  const titleKey = `notify.${item.type}.title`
  const bodyKey = `notify.${item.type}.body`
  const title = t(titleKey, params)
  const body = t(bodyKey, params)
  return {
    title: title === titleKey ? item.title : title,
    body: body === bodyKey ? item.body : body,
  }
}

export function notificationHref(item: any) {
  const data = item?.data || {}
  if (item.type === 'NegotiationUpdated' && ['wholesale','export'].includes(data.kind) && /^[a-zA-Z0-9-]+$/.test(data.request_id || '')) return `/negotiations/${data.kind}/${data.request_id}`
  if (data.ticket_id) return `/tickets/${data.ticket_id}`
  if (data.order_id) return `/orders/${data.order_id}`
  if (String(item?.type || "").startsWith("Order") || String(item?.type || "").startsWith("Payment")) return "/orders"
  if (String(item?.type || "").startsWith("Wholesale")) return "/orders?tab=wholesale"
  if (String(item?.type || "").startsWith("Export")) return "/orders?tab=export"
  if (String(item?.type || "").startsWith("Ticket")) return "/tickets"
  return ""
}

export function notificationKind(type = "") {
  if (type.startsWith("Order")) return "order"
  if (type.startsWith("Payment")) return "payment"
  if (type.startsWith("Ticket")) return "ticket"
  if (type.includes("Wholesale") || type.includes("Export") || type.includes("Quote") || type.includes("Proforma")) return "quote"
  return "info"
}
