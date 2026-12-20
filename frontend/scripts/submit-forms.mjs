// Run only on a fresh isolated fixture with external delivery off.
import assert from "node:assert/strict"
import { randomUUID } from "node:crypto"
import { chromium } from "playwright"
import { writeFile } from "node:fs/promises"

const rev = Number(process.env.QA_REVISION)
assert.ok(process.env.SALES_SANDBOX === "1" && Number.isInteger(rev) && rev >= 12 && rev <= 30)
const baseURL = "http://localhost:" + (13000+rev)
const api = "http://localhost:" + (18080+rev)
const health = await (await fetch(api+"/health")).json()
assert.ok(!health.email.enabled && !health.sms.enabled && health.email.errors)
async function login(role) {
  const response = await fetch(api+"/api/v1/auth/login",{
    method:"POST", headers:{"Content-Type":"application/json"},
    body:JSON.stringify({ email:role+"@damghan.com",password:role==="admin"?"AdminPass123!":"CustomerPass123!" }),
  })
  assert.ok(response.ok)
  return (await response.json()).access_token
}
const customer = await login("customer")
const admin = await login("admin")
const browser = await chromium.launch({ channel:"chrome" })
const checks = []
const receipt = Buffer.from("89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c020000000b4944415478da6364f80f00010501012718e3660000000049454e44ae426082","hex")
async function record(page, button, suffix) {
  const [response] = await Promise.all([
    page.waitForResponse(r => r.url().startsWith(api+"/") && r.request().method()==="POST" && new URL(r.url()).pathname.endsWith(suffix)),
    button.click(),
  ])
  assert.equal(response.status(),200,suffix+" returned "+response.status())
  return response.json()
}
async function inspect(page, lang, theme, width) {
  await page.waitForFunction(([locale,scheme])=>document.documentElement.lang===locale &&
    document.documentElement.classList.contains(scheme), [lang,theme])
  assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth+2), "overflow "+width)
}
async function visit(lang, theme, width) {
  const prefix = lang==="fa"?"":"/"+lang
  const config = {baseURL, colorScheme:theme, viewport:{ width,height:850 },reducedMotion:"reduce"}
  const create = async token => {
    const page = await browser.newPage(config)
    page.setDefaultTimeout(16000)
    await page.addInitScript(({token,baseURL})=>{
      if(location.origin!==baseURL) return
      localStorage.setItem("damghan-access",token)
      localStorage.setItem("damghan-theme","system")
      localStorage.setItem("damghan-cart", JSON.stringify([{product_slug:"damghan-baklava",packaging_code:"economic",weight_g:500,quantity:1}]))
    },{token,baseURL})
    return page
  }
  const page = await create(customer)
  const reviewer = await create(admin)
  const result = {lang,theme,width,passed:[],failed:[]}
  const go = async (target,path) => {
    await target.goto(prefix+path,{waitUntil:"domcontentloaded"})
    await inspect(target,lang,theme,width)
  }
  const exercise = async (name, fn) => {
    try {
      await fn()
      result.passed.push(name)
    } catch (error) {
      result.failed.push(name)
      console.log(lang,theme,width,name,error.message.split("\n")[0])
    }
  }
  const destination = async foreign => {
    if (foreign) await page.getByTestId("loc-country").selectOption("TR")
    await page.getByTestId("loc-province").selectOption(foreign?"istanbul":"tehran")
    await page.getByTestId("loc-city").selectOption({index:1})
  }
  let order
  await exercise("retail",async()=>{
    await go(page,"/checkout")
    for (const [field,value] of Object.entries({first_name:"QA",last_name:"Customer",phone:"09120000000",postal_code:"1234567890",line1:"QA address"}))
      await page.locator("#checkout-field-"+field).fill(value)
    await destination(false)
    await page.locator("select[name=shipping]").selectOption("iran-standard")
    await page.getByTestId("checkout-card-number").waitFor()
    await page.locator("[name=reference]").fill(randomUUID())
    await page.locator("[name=paid_on]").fill(new Date().toISOString().slice(0,10))
    await page.getByTestId("checkout-receipt-input").setInputFiles({name:"qa.png",mimeType:"image/png",buffer:receipt})
    await page.getByTestId("terms-consent").check()
    await inspect(page,lang,theme,width)
    order = await record(page,page.locator(".retail-flow__submit-order"),"/checkout/complete")
    assert.equal(order.payments[0].status,"receipt_submitted")
    await page.waitForURL(/confirmation/)
  })
  await exercise("ticket",async()=>{
    assert.ok(order)
    await go(page,"/tickets?order="+order.id)
    const panel = page.locator("form.ticket-modal__panel")
    await panel.locator("input.field").fill("QA order question")
    await panel.locator("textarea").fill("QA request about test order")
    await panel.locator("select.field").selectOption(order.id)
    const ticket = await record(page,panel.locator("footer .new-ticket-button"),"/tickets")
    assert.ok(ticket.id)
  })
  for(const kind of ["retail_foreign","wholesale","wholesale_foreign","export"]) {
    const foreign = kind!=="wholesale"
    const contract = foreign && kind!=="retail_foreign"
    const group = kind==="export"?"export":"wholesale"
    let request
    await exercise(kind,async()=>{
      await go(page,"/"+group+"/request"+(kind==="retail_foreign"?"?channel=retail":""))
      const form = page.locator("form").filter({has:page.getByTestId("loc-country")})
      const inputs = form.locator("input[placeholder]:not([type=number])")
      await inputs.first().fill("QA Customer")
      if(kind!=="retail_foreign") {
        await form.locator("[name=entity]").selectOption("company")
        await form.locator("[name=activity]").selectOption("restaurant")
        await inputs.nth(1).fill("QA")
      }
      await inputs.nth(kind==="retail_foreign"?2:3).fill("09120000000")
      await destination(foreign)
      await inputs.last().fill("QA address")
      await inspect(page,lang,theme,width)
      request = await record(page,form.locator("button.btn-primary"),"/requests")
      assert.ok(request.request_number)
    })
    await exercise(kind+"-review",async()=>{
      assert.ok(request)
      await go(reviewer,"/admin/"+group)
      await reviewer.locator("article").filter({hasText:request.request_number}).getByRole("button").click()
      const dialog=reviewer.getByTestId("admin-dialog")
      await dialog.locator("[name=unit_price]").fill("100")
      await dialog.locator("[name=shipping]").fill("10")
      if(contract) {
        await dialog.locator("[name=incoterm]").selectOption("FCA")
        await dialog.locator("[name=place]").fill("QA location")
        await dialog.locator("[name=terms]").fill("QA terms for isolated test only")
      }
      await dialog.locator("input[type=checkbox]").check()
      await inspect(reviewer,lang,theme,width)
      const pf=await record(reviewer,dialog.locator("form button.btn-primary"),"/proforma")
      assert.ok(pf.number)
    })
  }
  checks.push(result)
  console.log(lang,theme,width,result.passed.length,"passed",result.failed.length,"failed")
  await writeFile("forms-"+rev+".json",JSON.stringify(checks,null,2))
  await page.context().close()
  await reviewer.context().close()
}
try {
  for(const lang of ["fa","en","ar","tr"]) for(const theme of ["light","dark"]) for(const width of [360,768,1366]) {
    await visit(lang,theme,width)
    if (checks.length===1 && checks[0].failed.length) throw Error("First combination failed")
  }
} finally { await browser.close() }
assert.equal(checks.flatMap(item=>item.failed).length,0)
