// Short synthetic Event Timing samples. Field INP requires real traffic.
import { chromium } from "playwright"
import assert from "node:assert/strict"

const revision = Number(process.env.QA_REVISION)
assert.ok(process.env.SALES_SANDBOX === "1" && revision >= 8 && revision <= 30 && Number.isInteger(revision))
const browser = await chromium.launch({ channel: "chrome" })
try {
  for (const width of [360,1366]) {
    const page = await browser.newPage({ viewport: {width, height:820} })
    await page.addInitScript(() => {
      window.events = []
      window.metrics = {lcp:null, cls:0}
      new PerformanceObserver(entries => {
        for(const e of entries.getEntries()) if (e.interactionId) window.events.push([e.interactionId, e.duration])
      }).observe({type:"event", buffered:true, durationThreshold:16})
      new PerformanceObserver(entries => {
        for(const e of entries.getEntries()) window.metrics.lcp = e.startTime
      }).observe({type:"largest-contentful-paint", buffered:true})
      new PerformanceObserver(entries => {
        for(const e of entries.getEntries()) if(!e.hadRecentInput) window.metrics.cls += e.value
      }).observe({type:"layout-shift", buffered:true})
    })
    await page.goto("http://localhost:"+(13000+revision)+"/en/product")
    await page.locator(width < 768 ? ".product-mobile-buy button" : "[data-testid=add-to-cart]").first().waitFor()
    await page.evaluate(() => document.fonts.ready.then(()=>true))
    const tabs = page.locator(".product-media__thumbs button")
    const count = await tabs.count()
    assert.ok(count > 1)
    for (let i=1;i<=8;i++) {
      const tab = tabs.nth(i%count)
      await tab.click()
      assert.equal(await tab.getAttribute("aria-selected"), "true")
      await page.waitForTimeout(300)
    }
    const result = await page.evaluate(() => {
      const byType = {}
      for(const entry of performance.getEntriesByType("resource")) {
        const ext = new URL(entry.name).pathname.split(".").at(-1)
        const key = ["css","js","webp","woff2","jpg","png"].includes(ext) ? ext : "other"
        byType[key] = (byType[key] || 0) + entry.transferSize
      }
      const longest = window.events.reduce((n,[,ms]) => Math.max(n, ms),0)
      return {...window.metrics, interactionsAboveThreshold:new Set(window.events.map(row=>row[0])).size,
        worstInteractionMs:longest || "<16", byType}
    })
    console.log(JSON.stringify({width, clicks:8,...result}))
    await page.close()
  }
} finally { await browser.close() }
