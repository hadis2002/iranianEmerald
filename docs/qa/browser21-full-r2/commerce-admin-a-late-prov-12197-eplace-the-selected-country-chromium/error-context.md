# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: commerce-admin.spec.ts >> a late province response cannot replace the selected country
- Location: tests\e2e\commerce-admin.spec.ts:59:1

# Error details

```
Test timeout of 75000ms exceeded.
```

```
Error: locator.selectOption: Test timeout of 75000ms exceeded.
Call log:
  - waiting for getByTestId('loc-country')
    - locator resolved to <select value="IR" required="" tabindex="-1" aria-hidden="true" class="app-select-native" data-testid="loc-country">…</select>
  - attempting select option action
    2 × waiting for element to be visible and enabled
      - element is not visible
    - retrying select option action
    - waiting 20ms
    2 × waiting for element to be visible and enabled
      - element is not visible
    - retrying select option action
      - waiting 100ms
    138 × waiting for element to be visible and enabled
        - element is not visible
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
        - button "Notifications" [ref=f2e26] [cursor=pointer]:
          - generic [ref=f2e29]: 9+
        - button "L Leila Karimi" [ref=f2e31] [cursor=pointer]:
          - generic [ref=f2e32]: L
          - generic [ref=f2e33]: Leila Karimi
  - main [ref=f2e36]:
    - generic [ref=f2e37]:
      - heading "Iran wholesale · IRR" [level=1] [ref=f2e38]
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
          - paragraph [ref=f2e51]: Draft saved for this browser session
        - group [ref=f2e52]:
          - paragraph [ref=f2e53]: Minimum order (g) · 250
          - generic [ref=f2e54]:
            - text: Full name
            - textbox "Full name" [ref=f2e55]:
              - /placeholder: First name
              - text: Leila Karimi
          - generic [ref=f2e56]:
            - text: Legal form
            - combobox "Legal form" [ref=f2e57]:
              - option "Individual" [selected]
              - option "Company"
          - generic [ref=f2e58]:
            - text: Business activity
            - combobox "Business activity" [ref=f2e59]:
              - option "Individual" [selected]
              - option "Company"
              - option "Retail store"
              - option "Supermarket"
              - option "Hypermarket"
              - option "Restaurant"
              - option "Café"
              - option "Hotel"
              - option "Confectionery"
              - option "Wholesaler"
              - option "Distributor"
              - option "Importer"
              - option "Catering"
              - option "Organization"
              - option "Other"
          - generic [ref=f2e60]:
            - text: Company
            - textbox "Company" [ref=f2e61]
          - generic [ref=f2e62]:
            - text: Email
            - textbox "Email" [ref=f2e63]: customer@damghan.com
          - generic [ref=f2e64]:
            - text: Phone
            - textbox "Phone" [ref=f2e65]
        - button "Next" [ref=f2e67] [cursor=pointer]
  - contentinfo [ref=f2e68]:
    - generic [ref=f2e70]:
      - generic [ref=f2e71]:
        - link "Negin Sabz Iran" [ref=f2e72] [cursor=pointer]:
          - /url: /en
        - paragraph [ref=f2e74]: A Taste of Authentic Iran
        - paragraph [ref=f2e75]: Damghan baklava with pistachio and almond — for the table, gifting, and the world.
      - navigation "Explore" [ref=f2e76]:
        - paragraph [ref=f2e77]: Explore
        - list [ref=f2e78]:
          - listitem [ref=f2e79]:
            - link "Home" [ref=f2e80] [cursor=pointer]:
              - /url: /en
          - listitem [ref=f2e81]:
            - link "Sales terms and customer rights" [ref=f2e82] [cursor=pointer]:
              - /url: /en/terms
          - listitem [ref=f2e83]:
            - link "About" [ref=f2e84] [cursor=pointer]:
              - /url: /en/about
          - listitem [ref=f2e85]:
            - link "Journal" [ref=f2e86] [cursor=pointer]:
              - /url: /en/articles
          - listitem [ref=f2e87]:
            - link "Contact" [ref=f2e88] [cursor=pointer]:
              - /url: /en/contact
          - listitem [ref=f2e89]:
            - link "Support" [ref=f2e90] [cursor=pointer]:
              - /url: /en/support
      - navigation "Shop" [ref=f2e91]:
        - paragraph [ref=f2e92]: Shop
        - list [ref=f2e93]:
          - listitem [ref=f2e94]:
            - link "Baklava" [ref=f2e95] [cursor=pointer]:
              - /url: /en/product
          - listitem [ref=f2e96]:
            - link "Cart" [ref=f2e97] [cursor=pointer]:
              - /url: /en/cart
          - listitem [ref=f2e98]:
            - link "Track order" [ref=f2e99] [cursor=pointer]:
              - /url: /en/track-order
      - navigation "Services" [ref=f2e100]:
        - paragraph [ref=f2e101]: Services
        - list [ref=f2e102]:
          - listitem [ref=f2e103]:
            - link "Wholesale" [ref=f2e104] [cursor=pointer]:
              - /url: /en/wholesale
          - listitem [ref=f2e105]:
            - link "Export" [ref=f2e106] [cursor=pointer]:
              - /url: /en/export
      - navigation "Your account" [ref=f2e107]:
        - paragraph [ref=f2e108]: Your account
        - list [ref=f2e109]:
          - listitem [ref=f2e110]:
            - link "My orders" [ref=f2e111] [cursor=pointer]:
              - /url: /en/orders
          - listitem [ref=f2e112]:
            - link "Account" [ref=f2e113] [cursor=pointer]:
              - /url: /en/account
          - listitem [ref=f2e114]:
            - link "Tickets" [ref=f2e115] [cursor=pointer]:
              - /url: /en/tickets
    - generic [ref=f2e117]:
      - paragraph [ref=f2e118]:
        - generic [ref=f2e119]: © 2026
        - generic [ref=f2e120]: Negin Sabz Iran. All rights reserved.
      - link "IP Geolocation by DB-IP" [ref=f2e121] [cursor=pointer]:
        - /url: https://db-ip.com
  - button "Quick access" [ref=f2e123] [cursor=pointer]
```

# Test source

```ts
  1  | import { test, expect } from "@playwright/test"
  2  | import { signInCustomer } from "./helpers/auth"
  3  | 
  4  | test.skip(process.env.SALES_SANDBOX !== "1", "Requires disposable authenticated sales fixtures")
  5  | 
  6  | for (const lang of ["fa","en","ar","tr"]) {
  7  |   const prefix = lang === "fa" ? "" : "/" + lang
  8  |   test("business profile and receiving controls in " + lang, async ({ page }) => {
  9  |     await signInCustomer(page)
  10 |     await page.goto(prefix + "/account")
  11 |     const details = page.locator("details").filter({has:page.locator('select[name="entity"]')})
  12 |     await details.locator("summary").click()
  13 |     const entity = details.locator('[name="entity"]')
  14 |     const activity = details.locator('[name="activity"]')
  15 |     const company = details.locator('input[placeholder]')
  16 |     const original = [await entity.inputValue(),await activity.inputValue(),await company.inputValue()]
  17 |     await entity.selectOption("company")
  18 |     await activity.selectOption("restaurant")
  19 |     await company.fill("")
  20 |     await expect.poll(() => company.evaluate((el:HTMLInputElement) => el.validity.valueMissing)).toBe(true)
  21 |     const save = async () => {
  22 |       const result = page.waitForResponse(r => r.url().endsWith("/account/business") && r.request().method()==="PUT")
  23 |       await details.locator("form button").click()
  24 |       expect((await result).status()).toBe(200)
  25 |     }
  26 |     await company.fill("QA")
  27 |     await save()
  28 |     await page.reload()
  29 |     await details.locator("summary").click()
  30 |     await expect(entity).toHaveValue("company")
  31 |     await expect(activity).toHaveValue("restaurant")
  32 |     await entity.selectOption(original[0])
  33 |     await activity.selectOption(original[1])
  34 |     await company.fill(original[2])
  35 |     await save()
  36 |     await page.context().clearCookies()
  37 |     await page.evaluate(() => localStorage.removeItem("damghan-access"))
  38 |     await signInCustomer(page,"admin@damghan.com","AdminPass123!")
  39 |     await page.goto(prefix + "/admin/settings")
  40 |     const publication = page.getByTestId("publication-settings")
  41 |     await publication.locator("summary").click()
  42 |     await expect(publication.locator("select")).toHaveValue(lang)
  43 |     const heading = publication.locator("[name=invoice-heading]")
  44 |     await heading.fill("Version A")
  45 |     await publication.locator("select").selectOption(lang === "en" ? "fa" : "en")
  46 |     await expect(heading).not.toHaveValue("Version A")
  47 |     await publication.locator("select").selectOption(lang)
  48 |     await expect(heading).toHaveValue("Version A")
  49 |     await publication.locator("summary").click()
  50 |     const editor = page.locator("details").filter({has:page.locator("form input[name=card_number]")})
  51 |     await page.getByTestId("receiving-settings").locator("summary").click()
  52 |     await expect(editor.locator("input[name=card_number]")).toBeVisible()
  53 |     await expect(editor.locator("button")).toBeDisabled()
  54 |     await editor.locator("input[name=address]").fill("sandbox")
  55 |     await expect(editor.locator("button")).toBeDisabled()
  56 |   })
  57 | }
  58 | 
  59 | test("a late province response cannot replace the selected country", async ({ page }) => {
  60 |   await signInCustomer(page)
  61 |   let release!: () => void
  62 |   const gate = new Promise<void>(resolve => { release = resolve })
  63 |   const iran = page.waitForRequest(r => r.url().includes("/locations/provinces?") && new URL(r.url()).searchParams.get("country") === "IR")
  64 |   await page.route("**/locations/provinces?**", async route => {
  65 |     if (new URL(route.request().url()).searchParams.get("country") === "IR") await gate
  66 |     await route.continue()
  67 |   })
  68 |   try {
  69 |     await page.goto("/en/wholesale/request", {waitUntil:"domcontentloaded"})
  70 |     await iran
> 71 |     await page.getByTestId("loc-country").selectOption("TR")
     |                                           ^ Error: locator.selectOption: Test timeout of 75000ms exceeded.
  72 |     const province = page.getByTestId("loc-province")
  73 |     await province.selectOption("istanbul")
  74 |     const late = page.waitForResponse(r => r.url().includes("/locations/provinces?") && new URL(r.url()).searchParams.get("country") === "IR")
  75 |     release()
  76 |     await (await late).finished()
  77 |     await page.getByTestId("loc-city").selectOption({index:1})
  78 |     await expect(province).toHaveValue("istanbul")
  79 |     await expect(province.locator('option[value="tehran"]')).toHaveCount(0)
  80 |   } finally { release() }
  81 | })
  82 | 
```