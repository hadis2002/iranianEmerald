type DocumentKind = "proforma" | "invoice" | "contract" | "packing"
type DocumentText = {heading: string, footer: string}
type PublicationData = { content: {templates: Record<string, Record<DocumentKind, DocumentText>>} }

export function useDocumentTemplate() {
  const { request } = useApi()
  const { locale } = useI18n()
  const template = shallowRef<DocumentText>()
  async function loadTemplate(version: number | undefined, kind: DocumentKind) {
    // Older documents predate customizable text. Never substitute the newest version.
    if (!version) return
    const { content } = await request<PublicationData>("/api/v1/sales/terms", {query: {version}})
    template.value = content.templates[locale.value][kind]
  }
  return { template, loadTemplate }
}
