// Chrome lab measurements in the disposable QA environment, never a production load test.
import { chromium } from "playwright"
import assert from "node:assert/strict"

if (process.env.SALES_SANDBOX !== "1") throw new Error("Local sales sandbox required")
const revision = Number(process.env.QA_REVISION)
assert.ok(Number.isInteger(revision) && revision >= 8 && revision <= 30)
const browser = await chromium.launch({ channel: "chrome" })
try {
  for (const [site, api] of [[13007,18087],[13000+revision,18080+revision]]) {
    const baseURL = "http://localhost:" + site
    const response = await fetch("http://127.0.0.1:" + api + "/api/v1/auth/login",{
      method:"POST", headers:{"Content-Type":"application/json"},
      body:JSON.stringify({ email:"admin@damghan.com", password:"AdminPass123!" }),
    })
    assert.ok(response.ok)
    const {access_token} = await response.json()
    for (const path of ["/en/product","/en/admin/orders"]) {
      const page = await browser.newPage({ baseURL, viewport:{ width:1366,height:768 } })
      await page.addInitScript(({token,origin}) => {
        if (location.origin !== origin) return
        if (token) localStorage.setItem("damghan-access",token)
        window.metrics = { lcp:null, cls:0 }
        new PerformanceObserver(list => {
          for (const entry of list.getEntries()) window.metrics.lcp = entry.startTime
        }).observe({type:"largest-contentful-paint",buffered:true})
        new PerformanceObserver(list => {
          for (const entry of list.getEntries()) {
            if (!entry.hadRecentInput) window.metrics.cls += entry.value
          }
        }).observe({type:"layout-shift",buffered:true})
      }, {token:path.includes("admin") ? access_token : null,origin:baseURL})
      let requests = 0
      page.on("request",() => requests++)
      await page.goto(path)
      await page.waitForSelector(path.includes("admin") ? "tbody tr" : '[data-testid="add-to-cart"]')
      await page.waitForTimeout(2000)
      assert.equal(new URL(page.url()).pathname,path)
      const metrics = await page.evaluate(() => ({
        ...window.metrics,
        load:performance.getEntriesByType("navigation")[0].loadEventEnd,
        bytes:performance.getEntriesByType("resource").reduce((n,r)=>n+r.transferSize,0),
        rows:document.querySelectorAll("tbody tr").length,
      }))
      console.log(JSON.stringify({site,path,requests,...metrics}))
      await page.close()
    }
  }
} finally { await browser.close() }
