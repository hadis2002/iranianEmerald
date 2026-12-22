export function usePrivateDownload(errorKey='errors.offline') {
  const {request}=useApi()
  const {t}=useI18n()
  const busy=ref(false)
  const error=ref('')
  async function download(path:string,filename:string,query:Record<string,string>={}) {
    if(busy.value) return
    busy.value=true;error.value=''
    try {
      const file=await request<Blob>(path,{query,responseType:'blob'})
      const url=URL.createObjectURL(file)
      const link=document.createElement('a');link.href=url;link.download=filename;link.click()
      setTimeout(()=>URL.revokeObjectURL(url),5000)
    } catch {error.value=t(errorKey)}
    finally {busy.value=false}
  }
  return {download,busy,error}
}
