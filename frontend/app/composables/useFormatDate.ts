import { formatDate, formatDateTime } from "~/utils/datetime"

export function useFormatDate() {
  const { locale } = useI18n()
  function dt(value: string | Date | null | undefined) {
    return formatDateTime(value, locale.value)
  }
  function d(value: string | Date | null | undefined) {
    return formatDate(value, locale.value)
  }
  return { formatDateTime: dt, formatDate: d }
}
