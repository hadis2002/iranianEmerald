export function usePdfDownload() {
  const {locale}=useI18n()
  const file=usePrivateDownload('pdf.failed')
  async function download(path:string,name:string) {
    await file.download(path,name+'-'+locale.value+'.pdf',{language:locale.value})
  }
  return {download,busy:file.busy,error:file.error}
}
