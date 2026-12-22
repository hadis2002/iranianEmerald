# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: sales.spec.ts >> cancel confirmed retail sale and refund in full
- Location: tests\e2e\sales.spec.ts:20:3

# Error details

```
TimeoutError: locator.selectOption: Timeout 15000ms exceeded.
Call log:
  - waiting for locator('select[name=shipping]')
    - locator resolved to <select required="" class="field" name="shipping">…</select>
  - attempting select option action
    2 × waiting for element to be visible and enabled
      - did not find some options
    - retrying select option action
    - waiting 20ms
    2 × waiting for element to be visible and enabled
      - did not find some options
    - retrying select option action
      - waiting 100ms
    29 × waiting for element to be visible and enabled
       - did not find some options
     - retrying select option action
       - waiting 500ms

```

# Page snapshot

```yaml
- generic [ref=f2e3]:
  - link "Skip to content" [ref=f2e4] [cursor=pointer]:
    - /url: "#main"
  - banner [ref=f2e5]:
    - generic [ref=f2e6]:
      - link "Negin Sabz Iran" [ref=f2e7] [cursor=pointer]:
        - /url: /en
      - navigation "Main" [ref=f2e9]:
        - link "Baklava" [ref=f2e10] [cursor=pointer]:
          - /url: /en/product
        - link "Wholesale" [ref=f2e11] [cursor=pointer]:
          - /url: /en/wholesale
        - link "Export" [ref=f2e12] [cursor=pointer]:
          - /url: /en/export
        - link "Journal" [ref=f2e13] [cursor=pointer]:
          - /url: /en/articles
        - link "About" [ref=f2e14] [cursor=pointer]:
          - /url: /en/about
      - generic [ref=f2e15]:
        - button "Appearance" [ref=f2e17] [cursor=pointer]
        - link "Cart" [ref=f2e21] [cursor=pointer]:
          - /url: /en/cart
          - generic [ref=f2e24]: "1"
        - button "Notifications" [ref=f2e27] [cursor=pointer]:
          - generic [ref=f2e30]: 9+
        - button "L Leila Karimi" [ref=f2e32] [cursor=pointer]:
          - generic [ref=f2e33]: L
          - generic [ref=f2e34]: Leila Karimi
  - main [ref=f2e37]:
    - generic [ref=f2e38]:
      - generic [ref=f2e39]:
        - paragraph [ref=f2e40]: Negin Sabz Iran
        - heading "Checkout" [level=1] [ref=f2e41]
        - paragraph [ref=f2e42]: Retail checkout — domestic Iran delivery and card-to-card payment.
      - generic [ref=f2e43]:
        - generic [ref=f2e44]:
          - generic [ref=f2e45]:
            - generic [ref=f2e46]:
              - generic [ref=f2e47]: "1"
              - heading "Your details" [level=2] [ref=f2e48]
            - generic [ref=f2e49]:
              - generic [ref=f2e50]:
                - text: First name
                - textbox "First name" [ref=f2e51]: Test
              - generic [ref=f2e52]:
                - text: Last name
                - textbox "Last name" [ref=f2e53]
              - generic [ref=f2e54]:
                - text: Email
                - textbox "Email" [ref=f2e55]
              - generic [ref=f2e56]:
                - text: Phone
                - textbox "Phone" [active] [ref=f2e57]: "09120000000"
          - generic [ref=f2e58]:
            - generic [ref=f2e59]:
              - generic [ref=f2e60]: "2"
              - heading "Delivery address" [level=2] [ref=f2e61]
            - paragraph [ref=f2e62]: Delivery within Iran only — select province and city.
            - generic [ref=f2e63]:
              - generic [ref=f2e64]:
                - checkbox "Different recipient" [ref=f2e65]
                - text: Different recipient
              - generic [ref=f2e66]:
                - checkbox "Save this address" [ref=f2e67]
                - text: Save this address
            - generic [ref=f2e68]:
              - generic [ref=f2e69]:
                - generic [ref=f2e70]:
                  - combobox
                  - combobox [ref=f2e71] [cursor=pointer]:
                    - generic [ref=f2e72]: Province
                - generic [ref=f2e75]:
                  - combobox [disabled]
                  - combobox [disabled] [ref=f2e76]:
                    - generic [ref=f2e77]: Select a province first
              - generic [ref=f2e80]:
                - text: Exact address
                - textbox "Exact address" [ref=f2e81]:
                  - /placeholder: Address
              - generic [ref=f2e82]:
                - text: Postal code
                - textbox "Postal code" [ref=f2e83]
              - generic [ref=f2e84]:
                - text: Notes
                - textbox "Notes" [ref=f2e85]:
                  - /placeholder: Optional delivery notes for the courier
          - generic [ref=f2e86]:
            - generic [ref=f2e87]:
              - generic [ref=f2e88]: "3"
              - heading "Payment details" [level=2] [ref=f2e89]
            - paragraph [ref=f2e90]: 1. Transfer the final amount to the card below. 2. Upload your receipt on this page. 3. Management will review and update your order.
            - generic [ref=f2e91]:
              - text: Shipping
              - combobox "Shipping" [ref=f2e92]:
                - option "Shipping" [disabled] [selected]
        - complementary [ref=f2e93]:
          - generic [ref=f2e94]:
            - heading "Order summary" [level=2] [ref=f2e95]
            - list [ref=f2e96]:
              - listitem [ref=f2e97]:
                - generic [ref=f2e98]:
                  - paragraph [ref=f2e99]: Damghan Baklava
                  - paragraph [ref=f2e100]: "500 g · Packages: 1"
                  - paragraph [ref=f2e101]: Everyday
                  - paragraph [ref=f2e102]: 900,000 IRR
            - generic [ref=f2e103]:
              - generic [ref=f2e104]:
                - term [ref=f2e105]: Subtotal
                - definition [ref=f2e106]: 900,000 IRR
              - generic [ref=f2e107]:
                - term [ref=f2e108]: Shipping
                - definition [ref=f2e109]: 0 IRR
            - generic [ref=f2e110]:
              - generic [ref=f2e111]: Amount due
              - generic [ref=f2e112]: 900,000 IRR
          - generic [ref=f2e113]:
            - heading "Upload payment receipt *" [level=2] [ref=f2e114]
            - generic [ref=f2e115]:
              - text: Transfer date
              - textbox "Transfer date" [ref=f2e116]
            - generic [ref=f2e117]:
              - text: Amount · IRR
              - spinbutton "Amount · IRR" [ref=f2e118]
            - generic [ref=f2e119]:
              - text: Transfer reference
              - textbox "Transfer reference" [ref=f2e120]
            - paragraph [ref=f2e121]: A payment receipt is required to complete your order.
            - generic [ref=f2e122] [cursor=pointer]:
              - generic [ref=f2e123]: Choose receipt file
              - button "Choose receipt file" [ref=f2e124]
          - generic [ref=f2e125]:
            - paragraph [ref=f2e126]: Full payment is required before preparation. Check delivery charges and report any damage to support.
            - link "Sales terms and customer rights · Version 0" [ref=f2e127] [cursor=pointer]:
              - /url: /en/terms?version=0
            - generic [ref=f2e128]:
              - checkbox "I accept the sales terms for this order" [ref=f2e129]
              - text: I accept the sales terms for this order
          - button "Place order & submit receipt" [disabled] [ref=f2e130]
  - contentinfo [ref=f2e131]:
    - generic [ref=f2e133]:
      - generic [ref=f2e134]:
        - link "Negin Sabz Iran" [ref=f2e135] [cursor=pointer]:
          - /url: /en
        - paragraph [ref=f2e137]: A Taste of Authentic Iran
        - paragraph [ref=f2e138]: Damghan baklava with pistachio and almond — for the table, gifting, and the world.
      - navigation "Explore" [ref=f2e139]:
        - paragraph [ref=f2e140]: Explore
        - list [ref=f2e141]:
          - listitem [ref=f2e142]:
            - link "Home" [ref=f2e143] [cursor=pointer]:
              - /url: /en
          - listitem [ref=f2e144]:
            - link "Sales terms and customer rights" [ref=f2e145] [cursor=pointer]:
              - /url: /en/terms
          - listitem [ref=f2e146]:
            - link "About" [ref=f2e147] [cursor=pointer]:
              - /url: /en/about
          - listitem [ref=f2e148]:
            - link "Journal" [ref=f2e149] [cursor=pointer]:
              - /url: /en/articles
          - listitem [ref=f2e150]:
            - link "Contact" [ref=f2e151] [cursor=pointer]:
              - /url: /en/contact
          - listitem [ref=f2e152]:
            - link "Support" [ref=f2e153] [cursor=pointer]:
              - /url: /en/support
      - navigation "Shop" [ref=f2e154]:
        - paragraph [ref=f2e155]: Shop
        - list [ref=f2e156]:
          - listitem [ref=f2e157]:
            - link "Baklava" [ref=f2e158] [cursor=pointer]:
              - /url: /en/product
          - listitem [ref=f2e159]:
            - link "Cart" [ref=f2e160] [cursor=pointer]:
              - /url: /en/cart
          - listitem [ref=f2e161]:
            - link "Track order" [ref=f2e162] [cursor=pointer]:
              - /url: /en/track-order
      - navigation "Services" [ref=f2e163]:
        - paragraph [ref=f2e164]: Services
        - list [ref=f2e165]:
          - listitem [ref=f2e166]:
            - link "Wholesale" [ref=f2e167] [cursor=pointer]:
              - /url: /en/wholesale
          - listitem [ref=f2e168]:
            - link "Export" [ref=f2e169] [cursor=pointer]:
              - /url: /en/export
      - navigation "Your account" [ref=f2e170]:
        - paragraph [ref=f2e171]: Your account
        - list [ref=f2e172]:
          - listitem [ref=f2e173]:
            - link "My orders" [ref=f2e174] [cursor=pointer]:
              - /url: /en/orders
          - listitem [ref=f2e175]:
            - link "Account" [ref=f2e176] [cursor=pointer]:
              - /url: /en/account
          - listitem [ref=f2e177]:
            - link "Tickets" [ref=f2e178] [cursor=pointer]:
              - /url: /en/tickets
    - generic [ref=f2e180]:
      - paragraph [ref=f2e181]:
        - generic [ref=f2e182]: © 2026
        - generic [ref=f2e183]: Negin Sabz Iran. All rights reserved.
      - link "IP Geolocation by DB-IP" [ref=f2e184] [cursor=pointer]:
        - /url: https://db-ip.com
  - button "Quick access" [ref=f2e186] [cursor=pointer]
```

# Test source

```ts
  1   | import { test, expect, type Page, type Locator } from "@playwright/test"
  2   | import { randomBytes } from "node:crypto"
  3   | import { signInCustomer } from "./helpers/auth"
  4   | import sharp from 'sharp'
  5   | import jsQR from 'jsqr'
  6   | 
  7   | // Requires a dedicated database, messaging disabled and TEST wallet settings.
  8   | test.skip(process.env.SALES_SANDBOX !== "1", "Only run against a disposable sales sandbox")
  9   | 
  10  | async function submit(page: Page, button: Locator, suffix: string) {
  11  |   const wait = page.waitForResponse(r => r.request().method() === "POST" && new URL(r.url()).pathname.endsWith(suffix))
  12  |   await button.click()
  13  |   const response = await wait
  14  |   expect(response.status(), suffix).toBe(200)
  15  |   return response.json()
  16  | }
  17  | 
  18  | for (const scenario of ["retail", "retail_foreign", "wholesale", "wholesale_foreign", "export", "refund"]) {
  19  |   const mode = scenario === "refund" ? "retail" : scenario
  20  |   test(scenario === "refund" ? "cancel confirmed retail sale and refund in full" : mode + " through manual settlement and delivery", async ({ page, browser, baseURL }, info) => {
  21  |     test.setTimeout(110_000)
  22  |     page.setDefaultTimeout(15000)
  23  |     const admin = await browser.newPage({ baseURL })
  24  |     admin.setDefaultTimeout(15000)
  25  |     const foreign = mode.includes("foreign") || mode === "export"
  26  |     const contract = foreign && mode !== "retail_foreign"
  27  |     const kind = mode === "export" ? "export" : "wholesale"
  28  |     const ref = randomBytes(12).toString("hex")
  29  |     const proof = { name:"test.png", mimeType:"image/png", buffer:Buffer.from("89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c020000000b4944415478da6364f80f00010501012718e3660000000049454e44ae426082","hex") }
  30  |     const dialog = admin.getByTestId("admin-dialog")
  31  |     const capture = async (target: Page, label: string) => target.screenshot({path:info.outputPath(scenario+"-"+label+".png"),fullPage:true})
  32  |     let order: any
  33  |     const open = async () => {
  34  |       await admin.goto("/en/admin/orders")
  35  |       await admin.locator("tbody tr").filter({hasText:order.order_number}).getByRole("button").click()
  36  |       await expect(dialog).toBeVisible()
  37  |     }
  38  |     const detail = async () => {
  39  |       await page.goto("/en/orders/" + order.id)
  40  |       await expect(page.locator("h1")).toContainText(order.order_number)
  41  |     }
  42  |     try {
  43  |       await signInCustomer(page)
  44  |       await signInCustomer(admin,"admin@damghan.com","AdminPass123!")
  45  |       if (mode === "retail") {
  46  |         // The purchase action should be available without waiting for every gallery image.
  47  |         await page.goto("/en/product", { waitUntil: "domcontentloaded" })
  48  |         await expect(page.getByTestId("add-to-cart")).toBeEnabled()
  49  |         await page.getByTestId("add-to-cart").click()
  50  |         await page.getByTestId("cart-checkout").click()
  51  |       } else {
  52  |         await page.goto("/en/" + kind + "/request" + (mode === "retail_foreign" ? "?channel=retail" : ""))
  53  |         if (mode !== "retail_foreign") await page.getByPlaceholder("Company").fill("QA")
  54  |       }
  55  |       await page.getByPlaceholder("First name").fill("Test")
  56  |       await page.getByPlaceholder("Phone").fill("09120000000")
  57  |       if (mode !== "retail") {
  58  |         await page.getByTestId('request-next').click()
  59  |         await page.getByTestId('loc-country').selectOption(foreign ? 'TR' : 'IR')
  60  |       }
> 61  |       if (mode === "retail") await page.locator("select[name=shipping]").selectOption("iran-standard")
      |                                                                          ^ TimeoutError: locator.selectOption: Timeout 15000ms exceeded.
  62  |       await page.getByTestId("loc-province").selectOption(foreign ? "istanbul" : "tehran")
  63  |       await page.getByTestId("loc-city").selectOption({index:1})
  64  |       await page.getByPlaceholder("Address").fill("QA address")
  65  |       if (mode === "retail") {
  66  |         await page.getByPlaceholder("Last name").fill("Sample")
  67  |         await page.locator("#checkout-field-postal_code").fill("1234567890")
  68  |         await page.locator("[name=reference]").fill(ref)
  69  |         await page.locator("input[name=paid_on]").fill(new Date().toISOString().slice(0,10))
  70  |         await page.getByTestId("checkout-receipt-input").setInputFiles(proof)
  71  |         await page.getByTestId("terms-consent").check()
  72  |         order = await submit(page,page.locator(".retail-flow__submit-order"),"/checkout/complete")
  73  |         await page.waitForURL(/confirmation/)
  74  |       } else {
  75  |         await page.getByTestId('request-next').click()
  76  |         await page.getByTestId('request-next').click()
  77  |         await capture(page,"request")
  78  |         const req = await submit(page,page.getByRole("button",{name:"Submit",exact:true}),"/requests")
  79  |         await admin.goto("/en/admin/" + kind)
  80  |         await admin.locator("article").filter({hasText:req.request_number}).getByRole("button").click()
  81  |         await dialog.locator("[name=unit_price]").fill("100")
  82  |         await dialog.locator("[name=shipping]").fill("10")
  83  |         if (contract) {
  84  |           await dialog.locator("[name=incoterm]").selectOption("DAP")
  85  |           await dialog.locator("[name=place]").fill("QA location")
  86  |           await dialog.locator("[name=terms]").fill("TEST ONLY — no legal effect")
  87  |         }
  88  |         await dialog.locator("input[type=checkbox]").check()
  89  |         const pf = await submit(admin,dialog.getByText("Create quotation"),"/proforma")
  90  |         await page.goto("/en/invoices/" + pf.id)
  91  |         await expect(page.locator("article")).toContainText(pf.number)
  92  |         await page.pdf({path:info.outputPath(mode+"-proforma.pdf"),format:"A4"})
  93  |         await page.goto("/en/orders")
  94  |         const row = page.locator(".order-card").filter({hasText:req.request_number})
  95  |         await row.getByTestId("terms-consent").check()
  96  |         const accepted = await submit(page,row.locator(".quote-action .btn-primary"),"/accept")
  97  |         order = accepted.order
  98  |         await detail()
  99  |         if (contract) {
  100 |           await expect(page.locator("input[name=txid]")).toHaveCount(0)
  101 |           await open()
  102 |           if (mode === "wholesale_foreign") {
  103 |             const lines = Array.from({length: 100}, (_, i) => (i + 1) + ". Sandbox clause for PDF pagination — بند آزمایشی برای بررسی چاپ قرارداد")
  104 |             await dialog.locator("[name=agreement-terms]").fill(lines.join("\n"))
  105 |           }
  106 |           await dialog.locator("[name=agreement-reviewed]").check()
  107 |           await submit(admin,dialog.getByTestId("agreement-issue"),"/agreement")
  108 |           await page.goto("/en/agreement/"+order.id)
  109 |           await expect(page.locator("article")).toContainText(pf.number)
  110 |           if (mode === "wholesale_foreign") await expect(page.locator("article")).toContainText("100. Sandbox clause")
  111 |           await page.evaluate(() => document.fonts.ready.then(() => true))
  112 |           const agreementPDF = await page.pdf({path:info.outputPath(mode+"-agreement.pdf"),format:"A4"})
  113 |           await detail()
  114 |           await page.locator("[name=agreement-accepted]").check()
  115 |           await submit(page,page.getByTestId("agreement-accept"),"/agreement")
  116 |           const file = { name:"test.pdf",mimeType:"application/pdf",buffer:agreementPDF }
  117 |           await page.locator("input[name=file]").setInputFiles(file)
  118 |           await submit(page,page.getByRole("button",{name:"Submit",exact:true}),"/contract")
  119 |           await open()
  120 |           await dialog.locator("input[name=file]").setInputFiles(file)
  121 |           await submit(admin,dialog.getByRole("button",{name:"Submit",exact:true}),"/contract")
  122 |         }
  123 |         if (foreign) {
  124 |           await open()
  125 |           for (const [key,value] of Object.entries({usd_per_coin:"1",minutes:"30",precision:"6",source:"TEST"}))
  126 |             await dialog.locator("[name="+key+"]").fill(value)
  127 |           await dialog.locator("[name=legal_review]").check()
  128 |           await submit(admin,dialog.getByRole("button",{name:"Submit",exact:true}),"/rate")
  129 |           await detail()
  130 |           const qr=page.getByTestId('wallet-qr').getByRole('img')
  131 |           await expect(qr).toBeVisible()
  132 |           const rendered=await sharp(await qr.screenshot()).ensureAlpha().raw().toBuffer({resolveWithObject:true})
  133 |           const decoded=jsQR(new Uint8ClampedArray(rendered.data),rendered.info.width,rendered.info.height)
  134 |           expect(decoded?.data).toBe('test-only-not-a-real-address')
  135 |           const txid = randomBytes(32).toString("hex")
  136 |           await page.locator("[name=txid]").fill(txid)
  137 |           await capture(page,"payment")
  138 |           await expect(page.locator("[name=txid]")).toHaveValue(txid)
  139 |           await submit(page,page.getByRole("button",{name:"Submit",exact:true}),"/crypto")
  140 |         } else {
  141 |           await page.locator("[name=reference]").fill(ref)
  142 |           await page.locator("input[name=paid_on]").fill(new Date().toISOString().slice(0,10))
  143 |           await page.locator("input[name=file]").setInputFiles(proof)
  144 |           await submit(page,page.getByRole("button",{name:"Submit",exact:true}),"/receipt")
  145 |         }
  146 |       }
  147 |       await open()
  148 |       await dialog.locator("[name=received]").fill(order.total)
  149 |       if (foreign) await dialog.locator("[name=confirmations]").fill("3")
  150 |       await dialog.locator("[name=verified]").check()
  151 |       await capture(admin,"review")
  152 |       const paid = await submit(admin,dialog.getByText("Approve receipt"),"/receipt/review")
  153 |       expect(paid.status).toBe("confirmed")
  154 |       if (scenario === "refund") {
  155 |         await detail()
  156 |         async function decide(target:Page, label:string) {
  157 |           const support = target.locator("details").filter({hasText:"Order support"})
  158 |           if (!await support.evaluate(el => el.hasAttribute("open"))) await support.locator("summary").click()
  159 |           await support.locator("textarea").fill("QA reason " + label)
  160 |           await support.getByRole("button",{name:label,exact:true}).click()
  161 |           return submit(target,target.locator(".swal2-confirm"),"/case")
```