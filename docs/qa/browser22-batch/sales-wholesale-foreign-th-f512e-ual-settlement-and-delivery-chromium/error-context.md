# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: sales.spec.ts >> wholesale_foreign through manual settlement and delivery
- Location: tests\e2e\sales.spec.ts:18:3

# Error details

```
TimeoutError: page.waitForResponse: Timeout 15000ms exceeded while waiting for event "response"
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
        - button "Notifications" [ref=f2e26] [cursor=pointer]:
          - generic [ref=f2e29]: 9+
        - button "L Leila Karimi" [ref=f2e31] [cursor=pointer]:
          - generic [ref=f2e32]: L
          - generic [ref=f2e33]: Leila Karimi
  - main [ref=f2e36]:
    - generic [ref=f2e37]:
      - heading "International wholesale · USD" [level=1] [ref=f2e38]
      - generic [ref=f2e40]:
        - strong [ref=f2e41]: Damghan Baklava
        - paragraph [ref=f2e42]: We will review your request and send a proforma before payment.
      - generic [ref=f2e43]:
        - generic [ref=f2e44]:
          - paragraph [ref=f2e45]: Your request is reviewed before a final price is issued. Full payment follows the approved documents.
          - list [ref=f2e46]:
            - listitem [ref=f2e47]: 1 · Your details
            - listitem [ref=f2e48]: 2 · Delivery
            - listitem [ref=f2e49]: 3 · Quantity & packaging
            - listitem [ref=f2e50]: 4 · Review your request
          - status [ref=f2e51]: Draft saved for this browser session
        - group [ref=f2e52]:
          - generic [ref=f2e53]:
            - generic [ref=f2e54]:
              - combobox
              - combobox [ref=f2e55] [cursor=pointer]:
                - generic [ref=f2e56]: Türkiye
            - generic [ref=f2e59]:
              - combobox
              - combobox [ref=f2e60] [cursor=pointer]:
                - generic [ref=f2e61]: Istanbul
            - generic [ref=f2e64]:
              - text: City
              - textbox "City" [active] [ref=f2e65]
            - paragraph [ref=f2e66]: Enter the destination as used in the delivery address. The seller will review shipping feasibility.
          - generic [ref=f2e67]:
            - text: Exact address
            - textbox "Exact address" [ref=f2e68]:
              - /placeholder: Address
              - text: QA address
        - generic [ref=f2e69]:
          - button "Back" [ref=f2e70] [cursor=pointer]
          - button "Next" [ref=f2e71] [cursor=pointer]
  - contentinfo [ref=f2e72]:
    - generic [ref=f2e74]:
      - generic [ref=f2e75]:
        - link "Negin Sabz Iran" [ref=f2e76] [cursor=pointer]:
          - /url: /en
        - paragraph [ref=f2e78]: A Taste of Authentic Iran
        - paragraph [ref=f2e79]: Damghan baklava with pistachio and almond — for the table, gifting, and the world.
      - navigation "Explore" [ref=f2e80]:
        - paragraph [ref=f2e81]: Explore
        - list [ref=f2e82]:
          - listitem [ref=f2e83]:
            - link "Home" [ref=f2e84] [cursor=pointer]:
              - /url: /en
          - listitem [ref=f2e85]:
            - link "Sales terms and customer rights" [ref=f2e86] [cursor=pointer]:
              - /url: /en/terms
          - listitem [ref=f2e87]:
            - link "About" [ref=f2e88] [cursor=pointer]:
              - /url: /en/about
          - listitem [ref=f2e89]:
            - link "Journal" [ref=f2e90] [cursor=pointer]:
              - /url: /en/articles
          - listitem [ref=f2e91]:
            - link "Contact" [ref=f2e92] [cursor=pointer]:
              - /url: /en/contact
          - listitem [ref=f2e93]:
            - link "Support" [ref=f2e94] [cursor=pointer]:
              - /url: /en/support
      - navigation "Shop" [ref=f2e95]:
        - paragraph [ref=f2e96]: Shop
        - list [ref=f2e97]:
          - listitem [ref=f2e98]:
            - link "Baklava" [ref=f2e99] [cursor=pointer]:
              - /url: /en/product
          - listitem [ref=f2e100]:
            - link "Cart" [ref=f2e101] [cursor=pointer]:
              - /url: /en/cart
          - listitem [ref=f2e102]:
            - link "Track order" [ref=f2e103] [cursor=pointer]:
              - /url: /en/track-order
      - navigation "Services" [ref=f2e104]:
        - paragraph [ref=f2e105]: Services
        - list [ref=f2e106]:
          - listitem [ref=f2e107]:
            - link "Wholesale" [ref=f2e108] [cursor=pointer]:
              - /url: /en/wholesale
          - listitem [ref=f2e109]:
            - link "Export" [ref=f2e110] [cursor=pointer]:
              - /url: /en/export
      - navigation "Your account" [ref=f2e111]:
        - paragraph [ref=f2e112]: Your account
        - list [ref=f2e113]:
          - listitem [ref=f2e114]:
            - link "My orders" [ref=f2e115] [cursor=pointer]:
              - /url: /en/orders
          - listitem [ref=f2e116]:
            - link "Account" [ref=f2e117] [cursor=pointer]:
              - /url: /en/account
          - listitem [ref=f2e118]:
            - link "Tickets" [ref=f2e119] [cursor=pointer]:
              - /url: /en/tickets
    - generic [ref=f2e121]:
      - paragraph [ref=f2e122]:
        - generic [ref=f2e123]: © 2026
        - generic [ref=f2e124]: Negin Sabz Iran. All rights reserved.
      - link "IP Geolocation by DB-IP" [ref=f2e125] [cursor=pointer]:
        - /url: https://db-ip.com
  - button "Quick access" [ref=f2e127] [cursor=pointer]
```

# Test source

```ts
  1   | import { test, expect, type Page, type Locator } from "@playwright/test"
  2   | import { randomBytes } from "node:crypto"
  3   | import { signInCustomer } from "./helpers/auth"
  4   | 
  5   | // Requires a dedicated database, messaging disabled and TEST wallet settings.
  6   | test.skip(process.env.SALES_SANDBOX !== "1", "Only run against a disposable sales sandbox")
  7   | 
  8   | async function submit(page: Page, button: Locator, suffix: string) {
> 9   |   const wait = page.waitForResponse(r => r.request().method() === "POST" && new URL(r.url()).pathname.endsWith(suffix))
      |                     ^ TimeoutError: page.waitForResponse: Timeout 15000ms exceeded while waiting for event "response"
  10  |   await button.click()
  11  |   const response = await wait
  12  |   expect(response.status(), suffix).toBe(200)
  13  |   return response.json()
  14  | }
  15  | 
  16  | for (const scenario of ["retail", "retail_foreign", "wholesale", "wholesale_foreign", "export", "refund"]) {
  17  |   const mode = scenario === "refund" ? "retail" : scenario
  18  |   test(scenario === "refund" ? "cancel confirmed retail sale and refund in full" : mode + " through manual settlement and delivery", async ({ page, browser, baseURL }, info) => {
  19  |     test.setTimeout(110_000)
  20  |     page.setDefaultTimeout(15000)
  21  |     const admin = await browser.newPage({ baseURL })
  22  |     admin.setDefaultTimeout(15000)
  23  |     const foreign = mode.includes("foreign") || mode === "export"
  24  |     const contract = foreign && mode !== "retail_foreign"
  25  |     const kind = mode === "export" ? "export" : "wholesale"
  26  |     const ref = randomBytes(12).toString("hex")
  27  |     const proof = { name:"test.png", mimeType:"image/png", buffer:Buffer.from("89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c020000000b4944415478da6364f80f00010501012718e3660000000049454e44ae426082","hex") }
  28  |     const dialog = admin.getByTestId("admin-dialog")
  29  |     const capture = async (target: Page, label: string) => target.screenshot({path:info.outputPath(scenario+"-"+label+".png"),fullPage:true})
  30  |     let order: any
  31  |     const open = async () => {
  32  |       await admin.goto("/en/admin/orders")
  33  |       await admin.locator("tbody tr").filter({hasText:order.order_number}).getByRole("button").click()
  34  |       await expect(dialog).toBeVisible()
  35  |     }
  36  |     const detail = async () => {
  37  |       await page.goto("/en/orders/" + order.id)
  38  |       await expect(page.locator("h1")).toContainText(order.order_number)
  39  |     }
  40  |     try {
  41  |       await signInCustomer(page)
  42  |       await signInCustomer(admin,"admin@damghan.com","AdminPass123!")
  43  |       if (mode === "retail") {
  44  |         // The purchase action should be available without waiting for every gallery image.
  45  |         await page.goto("/en/product", { waitUntil: "domcontentloaded" })
  46  |         await expect(page.getByTestId("add-to-cart")).toBeEnabled()
  47  |         await page.getByTestId("add-to-cart").click()
  48  |         await page.getByTestId("cart-checkout").click()
  49  |       } else {
  50  |         await page.goto("/en/" + kind + "/request" + (mode === "retail_foreign" ? "?channel=retail" : ""))
  51  |         if (mode !== "retail_foreign") await page.getByPlaceholder("Company").fill("QA")
  52  |       }
  53  |       await page.getByPlaceholder("First name").fill("Test")
  54  |       await page.getByPlaceholder("Phone").fill("09120000000")
  55  |       if (mode !== "retail") {
  56  |         await page.getByTestId('request-next').click()
  57  |         await page.getByTestId('loc-country').selectOption(foreign ? 'TR' : 'IR')
  58  |       }
  59  |       if (mode === "retail") await page.locator("select[name=shipping]").selectOption("iran-standard")
  60  |       await page.getByTestId("loc-province").selectOption(foreign ? "istanbul" : "tehran")
  61  |       await page.getByTestId("loc-city").selectOption({index:1})
  62  |       await page.getByPlaceholder("Address").fill("QA address")
  63  |       if (mode === "retail") {
  64  |         await page.getByPlaceholder("Last name").fill("Sample")
  65  |         await page.locator("#checkout-field-postal_code").fill("1234567890")
  66  |         await page.locator("[name=reference]").fill(ref)
  67  |         await page.locator("input[name=paid_on]").fill(new Date().toISOString().slice(0,10))
  68  |         await page.getByTestId("checkout-receipt-input").setInputFiles(proof)
  69  |         await page.getByTestId("terms-consent").check()
  70  |         order = await submit(page,page.locator(".retail-flow__submit-order"),"/checkout/complete")
  71  |         await page.waitForURL(/confirmation/)
  72  |       } else {
  73  |         await page.getByTestId('request-next').click()
  74  |         await page.getByTestId('request-next').click()
  75  |         await capture(page,"request")
  76  |         const req = await submit(page,page.getByRole("button",{name:"Submit",exact:true}),"/requests")
  77  |         await admin.goto("/en/admin/" + kind)
  78  |         await admin.locator("article").filter({hasText:req.request_number}).getByRole("button").click()
  79  |         await dialog.locator("[name=unit_price]").fill("100")
  80  |         await dialog.locator("[name=shipping]").fill("10")
  81  |         if (contract) {
  82  |           await dialog.locator("[name=incoterm]").selectOption("DAP")
  83  |           await dialog.locator("[name=place]").fill("QA location")
  84  |           await dialog.locator("[name=terms]").fill("TEST ONLY — no legal effect")
  85  |         }
  86  |         await dialog.locator("input[type=checkbox]").check()
  87  |         const pf = await submit(admin,dialog.getByText("Create quotation"),"/proforma")
  88  |         await page.goto("/en/invoices/" + pf.id)
  89  |         await expect(page.locator("article")).toContainText(pf.number)
  90  |         await page.pdf({path:info.outputPath(mode+"-proforma.pdf"),format:"A4"})
  91  |         await page.goto("/en/orders")
  92  |         const row = page.locator(".order-card").filter({hasText:req.request_number})
  93  |         await row.getByTestId("terms-consent").check()
  94  |         const accepted = await submit(page,row.locator(".quote-action .btn-primary"),"/accept")
  95  |         order = accepted.order
  96  |         await detail()
  97  |         if (contract) {
  98  |           await expect(page.locator("input[name=txid]")).toHaveCount(0)
  99  |           await open()
  100 |           if (mode === "wholesale_foreign") {
  101 |             const lines = Array.from({length: 100}, (_, i) => (i + 1) + ". Sandbox clause for PDF pagination — بند آزمایشی برای بررسی چاپ قرارداد")
  102 |             await dialog.locator("[name=agreement-terms]").fill(lines.join("\n"))
  103 |           }
  104 |           await dialog.locator("[name=agreement-reviewed]").check()
  105 |           await submit(admin,dialog.getByTestId("agreement-issue"),"/agreement")
  106 |           await page.goto("/en/agreement/"+order.id)
  107 |           await expect(page.locator("article")).toContainText(pf.number)
  108 |           if (mode === "wholesale_foreign") await expect(page.locator("article")).toContainText("100. Sandbox clause")
  109 |           await page.evaluate(() => document.fonts.ready.then(() => true))
```