import { chromium } from "playwright"
import { readdir, mkdir, writeFile } from "node:fs/promises"
import assert from "node:assert/strict"

const port = Number(process.env.QA_REVISION)
if (process.env.SALES_SANDBOX !== "1" || !Number.isInteger(port) || port < 8 || port > 30) throw Error("Local QA builds only")
const baseURL = "http://localhost:" + (13000+port)
const api = "http://localhost:" + (18080+port) + "/api/v1/"
const evidence = "audit-" + port
await mkdir(evidence,{recursive:true})
async function request(path,token,body) {
  const result = await fetch(api+path,{method:body?"POST":"GET",body:JSON.stringify(body),
    headers:{"Content-Type":"application/json",...(token?{Authorization:"Bearer "+token}:{})}})
  assert.ok(result.ok,path+" "+result.status)
  return result.json()
}
const auth = async role => (await request("auth/login",null,{
  email:role+"@damghan.com",password:role==="admin"?"AdminPass123!":"CustomerPass123!",
})).access_token
const customer = await auth("customer")
const admin = await auth("admin")
const orders = await request("orders",customer)
const order = orders.find(item=>item.channel==="export" && item.trade.packing && item.trade.contract)
assert.ok(order,"First run the export workflow")
const invoice = (await request("invoices",customer)).find(i=>i.order_id===order.id)
const article = (await request("articles",customer))[0]
const ticket = (await request("tickets",customer))[0] || await request("tickets",customer,{
  subject:"Sandbox order",message:"QA order details",category:"order",order_id:order.id,
})
const paths = (await readdir("app/pages",{recursive:true})).filter(file=>file.endsWith(".vue"))
  .map(file=>"/"+file.replaceAll("\\","/").replace(/\.vue$/,"").replace(/(^|\/)index$/,""))
  .map(path=>path.replace("[id]",path.includes("invoices")?invoice.id:path.includes("tickets")?ticket.id:order.id)
    .replace("[slug]",article?.slug || "missing"))
  .map(p=>p==="/orders/confirmation"?p+"?order="+order.order_number:p)
paths.push("/wholesale/request?channel=retail","/tickets?order="+order.id)
const browser = await chromium.launch({channel:"chrome"})
const queue = ["fa","en","ar","tr"]
const results = []
const sleep = n=>new Promise(resolve=>setTimeout(resolve,n))
async function audit(lang) {
  const page = await browser.newPage({baseURL,viewport:{width:1366,height:850},reducedMotion:"reduce"})
  page.setDefaultTimeout(18000)
  await page.goto("/en/login")
  let problems = []
  page.on("pageerror",err=>problems.push("script "+err.name))
  page.on("console",msg=>{ if(/hydration.*mismatch/i.test(msg.text())) problems.push("hydration") })
  page.on("response",response=>{if(response.status()>=500) problems.push("HTTP "+response.status()+" "+new URL(response.url()).pathname)})
  const routes = [...paths].sort((a,b)=>roleFor(a).localeCompare(roleFor(b)))
  function roleFor(path) {
    return path.startsWith("/admin")?"admin":/\/(login|register|forgot-password|reset-password|auth\/google)/.test(path)?"guest":"buyer"
  }
  for(const path of routes) {
    problems = []
    const role = roleFor(path)
    const result = {lang,path,role,samples:[],problems}
    try {
      const prefix = lang==="fa"?"":"/"+lang
      const token = role==="admin"?admin:role==="buyer"?customer:""
      await page.evaluate(({token,origin})=>{
        if (location.origin!==origin) return
        if(token) localStorage.setItem("damghan-access",token)
        else localStorage.removeItem("damghan-access")
        localStorage.setItem("damghan-cart",JSON.stringify([{product_slug:"damghan-baklava",weight_g:500,quantity:1,packaging_code:"economic"}]))
        localStorage.setItem("damghan-theme","system")
      },{token,origin:baseURL})
      try {
        const response = await page.goto(prefix+path,{waitUntil:"domcontentloaded"})
        if(response?.status()>=400) problems.push("navigation "+response.status())
        await page.waitForFunction(()=>document.querySelector("#__nuxt") && document.body.innerText.trim().length>3)
        await page.evaluate(()=>document.fonts.ready.then(()=>true))
        await sleep(280)
        if(path==="/admin/orders") await page.locator("tbody tr button").first().click()
        if(path==="/admin/settings") {
          await page.getByTestId("publication-settings").locator("summary").click()
          await page.getByTestId("receiving-settings").locator("summary").click()
          await page.locator("input[name=card_number]").waitFor()
        }
        if(path==="/account") await page.locator("#account-profile details summary").first().click()
        if(path==="/admin/packaging" || path==="/admin/shipping") {
          const btn = page.locator("main button.btn-primary").first()
          if(await btn.isVisible()) await btn.click()
        }
        result.final = new URL(page.url()).pathname
        if(role==="admin" && !result.final.includes("/admin")) problems.push("admin redirect")
        if(!["/register","/auth/google/callback","/reset-password","/admin/permissions","/checkout/pay-mock"].includes(path.split("?")[0]) &&
          result.final.replace(/\/$/,"")!==(prefix+path.split("?")[0]).replace(/\/$/,"")) problems.push("redirect")
        for (const scheme of ["light","dark"]) {
          await page.emulateMedia({colorScheme:scheme})
          await page.waitForFunction(s=>document.documentElement.classList.contains(s),scheme,{timeout:1600})
          for (const width of [360,768,1366]) {
            await page.setViewportSize({width,height:850})
            await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))
            const info = await page.evaluate(()=>{
              const el=document.documentElement
              const body=document.body.innerText
              return {dir:el.dir,language:el.lang,overflow:el.scrollWidth-innerWidth,
                visible:body.trim().length,forms:document.forms.length,
                untranslated:body.match(/\b(?:trade|workflow|commerce|status|packing|admin|orders|priceWindow|receiving|catalogEditor)\.[a-z_]+/ig)?.slice(0,5) || []}
            })
            if(info.language!==lang || info.dir!==(lang==="ar"||lang==="fa"?"rtl":"ltr")) problems.push("locale")
            if(info.overflow>2) problems.push("overflow "+width+" "+info.overflow)
            if(!info.visible || info.untranslated.length) problems.push("copy "+info.untranslated.join(","))
            result.samples.push({scheme,width,forms:info.forms,overflow:info.overflow})
            if((scheme==="light" && width===1366 || scheme==="dark" && width===360)
               && ["/product","/checkout","/terms","/admin/orders","/admin/settings","/account","/export/request"].includes(path)){
              await page.screenshot({path:evidence+"/"+lang+"-"+path.slice(1).replaceAll("/","-")+"-"+scheme+".png"})
            }
          }
        }
      } finally { await page.emulateMedia({colorScheme:"light"}) }
    } catch(err) { problems.push(err.name+" "+err.message.split("\n")[0].slice(0,130)) }
    result.problems = [...new Set(problems)]
    results.push(result)
    if(result.problems.length) console.log(lang,path,result.problems)
    if(results.length%10===0) {
      console.log("audited",results.length)
      await writeFile(evidence+"/summary.json",JSON.stringify(results))
    }
  }
  await page.context().close()
}
try {
  while(queue.length) await Promise.all(queue.splice(0,2).map(audit))
} finally {
  await writeFile(evidence+"/summary.json",JSON.stringify(results))
  await browser.close()
}
console.log("routes",paths.length,"visits",results.length,"combinations",results.reduce((n,r)=>n+r.samples.length,0),"flagged",results.filter(r=>r.problems.length).length)
if (results.some(r=>r.problems.length)) process.exitCode = 1
