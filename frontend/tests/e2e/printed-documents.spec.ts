import { test, expect } from "@playwright/test"
import { signInCustomer } from "./helpers/auth"

// Execute after sales.spec.ts against the same disposable QA database.
test.skip(process.env.SALES_DOCUMENT_QA !== "1" || process.env.SALES_SANDBOX !== "1",
  "Requires an existing sandbox export invoice")
test("export invoice at mobile and desktop widths in all four languages", async ({ page }, info) => {
  test.setTimeout(120000)
  await signInCustomer(page)
  const headers = await page.evaluate(() => ({ Authorization: "Bearer " + localStorage.getItem("damghan-access") }))
  const api = process.env.NUXT_PUBLIC_API_BASE
  const result = await page.request.get(api + "/api/v1/invoices",{headers})
  expect(result.ok()).toBe(true)
  const doc = (await result.json()).find((d:any) =>
    d.kind === "export" && d.status === "final" && typeof d.details.seller === "string")
  expect(doc).toBeTruthy()
  for (const lang of ["fa","en","tr","ar"]) {
    await page.goto((lang === "fa" ? "" : "/" + lang) + "/invoices/" + doc.id)
    await expect(page.locator("html")).toHaveAttribute("lang",lang)
    await expect(page.locator("html")).toHaveAttribute("dir",["fa","ar"].includes(lang) ? "rtl" : "ltr")
    const paper = page.locator(".sheet article")
    await expect(paper).toContainText(doc.number)
    await expect(paper).not.toContainText("sha256")
    await expect(paper).not.toContainText("trade.")
    for (const width of [360,1280]) {
      await page.setViewportSize({width,height:820})
      await expect.poll(() => page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width+1)
    }
    await page.evaluate(() => document.fonts.ready.then(() => true))
    await page.pdf({path:info.outputPath("sample-"+lang+".pdf"),format:"A4"})
  }
})
