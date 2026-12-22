import {firefox,webkit} from 'playwright'
import {writeFile} from 'node:fs/promises'
if(process.env.SALES_SANDBOX!=='1')throw new Error('Isolated QA required')
const report=[]
for(const [name,type] of [['firefox',firefox],['webkit',webkit]]){
  let browser
  try{
    browser=await type.launch()
    for(const locale of ['fa','en','ar','tr'])for(const mode of ['light','dark']){
      const context=await browser.newContext({viewport:{width:mode==='light'?390:1366,height:900},reducedMotion:'reduce'})
      await context.addInitScript(value=>localStorage.setItem('damghan-theme',value),mode)
      const page=await context.newPage(),errors=[]
      page.on('pageerror',error=>errors.push(error.message))
      for(const path of ['/product','/shop','/delivery-rules','/login']){
        await page.goto('http://localhost:13021'+(locale==='fa'?'':'/'+locale)+path)
        await page.waitForLoadState('networkidle')
        const result=await page.evaluate(()=>({dir:document.documentElement.dir,lang:document.documentElement.lang,overflow:document.documentElement.scrollWidth-innerWidth,main:document.querySelectorAll('main').length}))
        if(result.dir!==(['fa','ar'].includes(locale)?'rtl':'ltr')||result.lang!==locale||result.overflow>2||result.main!==1||errors.length)throw new Error(JSON.stringify({path,result,errors}))
      }
      report.push({browser:name,locale,mode,pages:4,result:'passed'});console.log(JSON.stringify(report.at(-1)))
      await context.close()
    }
  }catch(error){report.push({browser:name,result:'failed_or_unavailable',error:String(error.message).slice(0,1600)});console.log(JSON.stringify(report.at(-1)))}
  finally{await browser?.close()}
}
await writeFile('../docs/qa/crossbrowser22.json',JSON.stringify(report,null,2))
if(report.some(row=>row.result!=='passed'))process.exitCode=1
