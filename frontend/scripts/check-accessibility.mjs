// Read-only browser audit of the isolated preview. Reports every finding without hiding rules.
import {chromium} from 'playwright'
import {createRequire} from 'node:module'
import {writeFile} from 'node:fs/promises'
const require=createRequire(new URL('../../.qa-tools/package.json',import.meta.url))
const {default:AxeBuilder}=require('@axe-core/playwright')
if(process.env.SALES_SANDBOX!=='1')throw new Error('Isolated QA preview required')
const origin=process.env.PLAYWRIGHT_BASE_URL||'http://localhost:13021'
const browser=await chromium.launch({channel:'chrome'})
const report=[]
try{
  for(const mode of ['light','dark'])for(const role of ['public','customer','admin']){
    const context=await browser.newContext({viewport:{width:mode==='light'?390:1366,height:900}})
    await context.addInitScript(value=>localStorage.setItem('damghan-theme',value),mode)
    if(role!=='public'){
      const response=await fetch((process.env.NUXT_PUBLIC_API_BASE||'http://localhost:18021')+'/api/v1/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email:role+'@damghan.com',password:role==='admin'?'AdminPass123!':'CustomerPass123!'})})
      if(!response.ok)throw new Error('QA login failed: '+response.status)
      const {access_token}=await response.json()
      await context.addInitScript(token=>localStorage.setItem('damghan-access',token),access_token)
    }
    const page=await context.newPage()
    const paths=role==='public'?['/en/product','/en/shop','/en/delivery-rules']:role==='customer'?['/en/account','/en/orders','/en/wholesale/request']:['/en/admin','/en/admin/pricing','/en/admin/packaging']
    for(const path of paths){
      await page.goto(origin+path);await page.waitForLoadState('networkidle');await page.evaluate(()=>document.fonts.ready)
      const result=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa']).analyze()
      const entry={role,mode,path,violations:result.violations.map(v=>({id:v.id,impact:v.impact,help:v.help,nodes:v.nodes.map(n=>({html:n.html,target:n.target,summary:n.failureSummary}))})),incomplete:result.incomplete.map(v=>({id:v.id,nodes:v.nodes.length}))}
      report.push(entry);console.log(JSON.stringify({role,mode,path,violations:entry.violations.map(v=>v.id)}))
    }
    await context.close()
  }
}finally{await browser.close();await writeFile('../docs/qa/accessibility22.json',JSON.stringify(report,null,2))}
if(report.some(row=>row.violations.length))process.exitCode=1
