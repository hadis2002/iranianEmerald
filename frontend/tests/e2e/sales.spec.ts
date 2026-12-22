import { test, expect, type Page, type Locator } from "@playwright/test"
import { randomBytes } from "node:crypto"
import { signInCustomer } from "./helpers/auth"
import sharp from 'sharp'
import jsQR from 'jsqr'

// Requires a dedicated database, messaging disabled and TEST wallet settings.
test.skip(process.env.SALES_SANDBOX !== "1", "Only run against a disposable sales sandbox")

async function submit(page: Page, button: Locator, suffix: string) {
  const wait = page.waitForResponse(r => r.request().method() === "POST" && new URL(r.url()).pathname.endsWith(suffix))
  await button.click()
  const response = await wait
  expect(response.status(), suffix).toBe(200)
  return response.json()
}

for (const scenario of ["retail", "retail_foreign", "wholesale", "wholesale_foreign", "export", "refund"]) {
  const mode = scenario === "refund" ? "retail" : scenario
  test(scenario === "refund" ? "cancel confirmed retail sale and refund in full" : mode + " through manual settlement and delivery", async ({ page, browser, baseURL }, info) => {
    test.setTimeout(110_000)
    page.setDefaultTimeout(15000)
    const admin = await browser.newPage({ baseURL })
    admin.setDefaultTimeout(15000)
    const foreign = mode.includes("foreign") || mode === "export"
    const contract = foreign && mode !== "retail_foreign"
    const kind = mode === "export" ? "export" : "wholesale"
    const ref = randomBytes(12).toString("hex")
    const proof = { name:"test.png", mimeType:"image/png", buffer:Buffer.from("89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c020000000b4944415478da6364f80f00010501012718e3660000000049454e44ae426082","hex") }
    const dialog = admin.getByTestId("admin-dialog")
    const capture = async (target: Page, label: string) => target.screenshot({path:info.outputPath(scenario+"-"+label+".png"),fullPage:true})
    let order: any
    const open = async () => {
      await admin.goto("/en/admin/orders")
      await admin.locator("tbody tr").filter({hasText:order.order_number}).getByRole("button").click()
      await expect(dialog).toBeVisible()
    }
    const detail = async () => {
      await page.goto("/en/orders/" + order.id)
      await expect(page.locator("h1")).toContainText(order.order_number)
    }
    try {
      await signInCustomer(page)
      await signInCustomer(admin,"admin@damghan.com","AdminPass123!")
      if (mode === "retail") {
        // The purchase action should be available without waiting for every gallery image.
        await page.goto("/en/product", { waitUntil: "domcontentloaded" })
        await expect(page.getByTestId("add-to-cart")).toBeEnabled()
        await page.getByTestId("add-to-cart").click()
        await page.getByTestId("cart-checkout").click()
      } else {
        await page.goto("/en/" + kind + "/request" + (mode === "retail_foreign" ? "?channel=retail" : ""))
        if (mode !== "retail_foreign") await page.getByPlaceholder("Company").fill("QA")
      }
      await page.getByPlaceholder("First name").fill("Test")
      await page.getByPlaceholder("Phone").fill("09120000000")
      if (mode !== "retail") {
        await page.getByTestId('request-next').click()
        await page.getByTestId('loc-country').selectOption(foreign ? 'TR' : 'IR')
      }
      if (mode === "retail") await page.locator("select[name=shipping]").selectOption("iran-standard")
      await page.getByTestId("loc-province").selectOption(foreign ? "istanbul" : "tehran")
      await page.getByTestId("loc-city").selectOption({index:1})
      await page.getByPlaceholder("Address").fill("QA address")
      if (mode === "retail") {
        await page.getByPlaceholder("Last name").fill("Sample")
        await page.locator("#checkout-field-postal_code").fill("1234567890")
        await page.locator("[name=reference]").fill(ref)
        await page.locator("input[name=paid_on]").fill(new Date().toISOString().slice(0,10))
        await page.getByTestId("checkout-receipt-input").setInputFiles(proof)
        await page.getByTestId("terms-consent").check()
        order = await submit(page,page.locator(".retail-flow__submit-order"),"/checkout/complete")
        await page.waitForURL(/confirmation/)
      } else {
        await page.getByTestId('request-next').click()
        await page.getByTestId('request-next').click()
        await capture(page,"request")
        const req = await submit(page,page.getByRole("button",{name:"Submit",exact:true}),"/requests")
        await admin.goto("/en/admin/" + kind)
        await admin.locator("article").filter({hasText:req.request_number}).getByRole("button").click()
        await dialog.locator("[name=unit_price]").fill("100")
        await dialog.locator("[name=shipping]").fill("10")
        if (contract) {
          await dialog.locator("[name=incoterm]").selectOption("DAP")
          await dialog.locator("[name=place]").fill("QA location")
          await dialog.locator("[name=terms]").fill("TEST ONLY — no legal effect")
        }
        await dialog.locator("input[type=checkbox]").check()
        const pf = await submit(admin,dialog.getByText("Create quotation"),"/proforma")
        await page.goto("/en/invoices/" + pf.id)
        await expect(page.locator("article")).toContainText(pf.number)
        await page.pdf({path:info.outputPath(mode+"-proforma.pdf"),format:"A4"})
        await page.goto("/en/orders")
        const row = page.locator(".order-card").filter({hasText:req.request_number})
        await row.getByTestId("terms-consent").check()
        const accepted = await submit(page,row.locator(".quote-action .btn-primary"),"/accept")
        order = accepted.order
        await detail()
        if (contract) {
          await expect(page.locator("input[name=txid]")).toHaveCount(0)
          await open()
          if (mode === "wholesale_foreign") {
            const lines = Array.from({length: 100}, (_, i) => (i + 1) + ". Sandbox clause for PDF pagination — بند آزمایشی برای بررسی چاپ قرارداد")
            await dialog.locator("[name=agreement-terms]").fill(lines.join("\n"))
          }
          await dialog.locator("[name=agreement-reviewed]").check()
          await submit(admin,dialog.getByTestId("agreement-issue"),"/agreement")
          await page.goto("/en/agreement/"+order.id)
          await expect(page.locator("article")).toContainText(pf.number)
          if (mode === "wholesale_foreign") await expect(page.locator("article")).toContainText("100. Sandbox clause")
          await page.evaluate(() => document.fonts.ready.then(() => true))
          const agreementPDF = await page.pdf({path:info.outputPath(mode+"-agreement.pdf"),format:"A4"})
          await detail()
          await page.locator("[name=agreement-accepted]").check()
          await submit(page,page.getByTestId("agreement-accept"),"/agreement")
          const file = { name:"test.pdf",mimeType:"application/pdf",buffer:agreementPDF }
          await page.locator("input[name=file]").setInputFiles(file)
          await submit(page,page.getByRole("button",{name:"Submit",exact:true}),"/contract")
          await open()
          await dialog.locator("input[name=file]").setInputFiles(file)
          await submit(admin,dialog.getByRole("button",{name:"Submit",exact:true}),"/contract")
        }
        if (foreign) {
          await open()
          for (const [key,value] of Object.entries({usd_per_coin:"1",minutes:"30",precision:"6",source:"TEST"}))
            await dialog.locator("[name="+key+"]").fill(value)
          await dialog.locator("[name=legal_review]").check()
          await submit(admin,dialog.getByRole("button",{name:"Submit",exact:true}),"/rate")
          await detail()
          const qr=page.getByTestId('wallet-qr').getByRole('img')
          await expect(qr).toBeVisible()
          const rendered=await sharp(await qr.screenshot()).ensureAlpha().raw().toBuffer({resolveWithObject:true})
          const decoded=jsQR(new Uint8ClampedArray(rendered.data),rendered.info.width,rendered.info.height)
          expect(decoded?.data).toBe('test-only-not-a-real-address')
          const txid = randomBytes(32).toString("hex")
          await page.locator("[name=txid]").fill(txid)
          await capture(page,"payment")
          await expect(page.locator("[name=txid]")).toHaveValue(txid)
          await submit(page,page.getByRole("button",{name:"Submit",exact:true}),"/crypto")
        } else {
          await page.locator("[name=reference]").fill(ref)
          await page.locator("input[name=paid_on]").fill(new Date().toISOString().slice(0,10))
          await page.locator("input[name=file]").setInputFiles(proof)
          await submit(page,page.getByRole("button",{name:"Submit",exact:true}),"/receipt")
        }
      }
      await open()
      await dialog.locator("[name=received]").fill(order.total)
      if (foreign) await dialog.locator("[name=confirmations]").fill("3")
      await dialog.locator("[name=verified]").check()
      await capture(admin,"review")
      const paid = await submit(admin,dialog.getByText("Approve receipt"),"/receipt/review")
      expect(paid.status).toBe("confirmed")
      if (scenario === "refund") {
        await detail()
        async function decide(target:Page, label:string) {
          const support = target.locator("details").filter({hasText:"Order support"})
          if (!await support.evaluate(el => el.hasAttribute("open"))) await support.locator("summary").click()
          await support.locator("textarea").fill("QA reason " + label)
          await support.getByRole("button",{name:label,exact:true}).click()
          return submit(target,target.locator(".swal2-confirm"),"/case")
        }
        expect((await decide(page,"Request cancellation")).trade.cancellation.state).toBe("requested")
        await open()
        await decide(admin,"Internal note")
        expect((await decide(admin,"Approve cancellation")).trade.cancellation.state).toBe("refund_due")
        const form = dialog.locator("details").filter({hasText:"Record completed refund"})
        await form.locator("summary").click()
        for (const [i,value] of [order.total,ref,"QA refund","1234"].entries())
          await form.locator("input.field").nth(i).fill(value)
        await form.getByRole("checkbox").check()
        await form.getByRole("button").click()
        expect((await submit(admin,admin.locator(".swal2-confirm"),"/refunds")).status).toBe("refunded")
        await detail()
        await expect(page.locator(".order-detail-page")).toContainText(ref)
        await expect(page.locator(".order-detail-page")).not.toContainText("QA reason Internal note")
        await capture(page,"completed")
        return
      }
      if (mode === "export") {
        const docs = dialog.locator("details").filter({hasText:"Documents and evidence"})
        await docs.locator("summary").click()
        await docs.locator('input[value="origin"]').check()
        await submit(admin,docs.getByRole("button",{name:"Save",exact:true}),"/requirements")
        await docs.locator("select").selectOption("origin")
        await docs.locator('input[type="file"]').setInputFiles(proof)
        const uploaded = await submit(admin,docs.getByRole("button",{name:"Submit",exact:true}),"/documents/origin")
        expect(uploaded.trade.documents.at(-1).kind).toBe("origin")
        await docs.locator("summary").click()
      }
      for (const state of ["Preparing","Ready to ship","Shipped","Delivered"]) {
        if (state === "Shipped") {
          if (mode === "export") {
            const packing = dialog.locator("details").filter({hasText:"Packing list"})
            await packing.locator("summary").click()
            for (const [key,value] of Object.entries({shipment:ref,packages:"5",cartons:"1",gross_g:"5200",
              dimensions_cm:"20 x 30 x 40",materials:"TEST",marks:"QA-1..5"}))
              await packing.locator("[name="+key+"]").fill(value)
            await submit(admin,packing.getByRole("button",{name:"Submit",exact:true}),"/packing")
          }
          await dialog.locator("[name=tracking_number]").fill(ref)
          await dialog.locator("[name=batch]").fill("TEST")
          await dialog.locator("[name=produced_on]").fill(new Date(Date.now()-86400000).toISOString().slice(0,10))
          await dialog.locator("[name=expires_on]").fill(new Date(Date.now()+86400000*7).toISOString().slice(0,10))
          if (foreign) await dialog.locator("[name=clearance_checked]").check()
        }
        await dialog.getByRole("button",{name:state,exact:true}).click()
        await submit(admin,admin.locator(".swal2-confirm"),"/status")
      }
      await detail()
      await expect(page.locator(".order-detail-page")).toContainText(ref)
      await expect(page.getByTestId('wallet-qr')).toHaveCount(0)
      await capture(page,"delivered")
      if (mode === "export") {
        await page.getByRole("link",{name:"Packing list"}).click()
        await page.waitForURL(/\/packing\/[^/]+$/)
        await expect(page.locator("dl")).toContainText("QA-1..5")
        await page.pdf({path:info.outputPath("export-packing.pdf"),format:"A4"})
      }
      await page.goto("/en/orders")
      await page.locator(".invoice-card").filter({hasText:paid.trade.invoice}).getByRole("link").click()
      await page.waitForURL(/\/invoices\/[^/]+$/)
      await expect(page.locator(".sheet article")).toContainText(paid.trade.invoice)
      await expect(page.locator(".sheet article")).not.toContainText("sha256")
      const downloading=page.waitForEvent('download')
      await page.getByRole('button',{name:'Download PDF',exact:true}).click()
      const downloaded=await downloading
      expect(downloaded.suggestedFilename()).toMatch(/-en\.pdf$/)
      expect(await downloaded.path()).toBeTruthy()
      await page.pdf({path:info.outputPath(mode+"-invoice.pdf"),format:"A4"})
      await detail()
      await page.getByRole('button',{name:'Order again',exact:true}).click()
      if(mode==='retail') {
        await expect(page).toHaveURL(/\/cart$/)
        await expect(page.locator('main')).toContainText('500')
      } else {
        await expect(page).toHaveURL(/\/request\?.*reorder=/)
        await expect(page.getByPlaceholder('Email',{exact:true})).toHaveValue('customer@damghan.com')
      }
    } finally { await admin.close() }
  })
}
