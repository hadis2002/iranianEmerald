# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: journeys.spec.ts >> location combobox uses a searchable custom panel
- Location: tests\e2e\journeys.spec.ts:90:1

# Error details

```
Test timeout of 75000ms exceeded.
```

```
Error: locator.click: Test timeout of 75000ms exceeded.
Call log:
  - waiting for getByTestId('loc-country-trigger')
    - locator resolved to <button type="button" role="combobox" aria-expanded="false" aria-haspopup="listbox" class="app-select-trigger" aria-controls="app-select-v-0-0" data-testid="loc-country-trigger">…</button>
  - attempting click action
    2 × waiting for element to be visible, enabled and stable
      - element is not visible
    - retrying click action
    - waiting 20ms
    2 × waiting for element to be visible, enabled and stable
      - element is not visible
    - retrying click action
      - waiting 100ms
    131 × waiting for element to be visible, enabled and stable
        - element is not visible
      - retrying click action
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
            - textbox "Phone" [active] [ref=f2e65]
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
  1   | import { test, expect } from "@playwright/test";
  2   | import { signInCustomer } from "./helpers/auth";
  3   | 
  4   | test("homepage language and theme", async ({ page }) => {
  5   |   await page.goto("/en");
  6   |   await expect(page.getByRole("heading", { name: /Damghan Baklava/i })).toBeVisible();
  7   |   await page.locator(".preferences-menu .utility-button").click()
  8   |   await page.locator(".language-list button").first().click()
  9   |   await expect(page.locator("html")).toHaveAttribute("lang","fa")
  10  | });
  11  | 
  12  | test("product to cart", async ({ page }) => {
  13  |   await page.goto("/en/product");
  14  |   await expect(page.getByRole("heading", { level: 1, name: /Baklava/i })).toBeVisible();
  15  |   await page.getByTestId("add-to-cart").click();
  16  |   await expect(page).toHaveURL(/cart/, { timeout: 15000 });
  17  | });
  18  | 
  19  | test("registration uses the unified OTP login", async ({ page }) => {
  20  |   await page.goto("/en/register")
  21  |   await expect(page).toHaveURL(/login/)
  22  |   await expect(page.locator("input[name=phone]")).toBeVisible()
  23  |   await expect(page.getByTestId("google-sign-in")).toBeVisible()
  24  | })
  25  | 
  26  | test("rtl english turkish", async ({ page }) => {
  27  |   await page.goto("/");
  28  |   await expect(page.locator("html")).toHaveAttribute("lang", /fa|ar|en|tr/);
  29  |   await page.goto("/en");
  30  |   await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
  31  |   await page.goto("/ar");
  32  |   await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  33  |   await page.goto("/tr");
  34  |   await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
  35  | });
  36  | 
  37  | test("theme dark class", async ({ page }) => {
  38  |   await page.goto("/en");
  39  |   await page.locator(".preferences-menu .utility-button").click()
  40  |   await page.locator(".theme-grid button").nth(1).click()
  41  |   await expect(page.locator("html")).toHaveClass(/dark/, { timeout: 10000 });
  42  | });
  43  | 
  44  | test("mobile product viewport", async ({ page }) => {
  45  |   await page.setViewportSize({ width: 390, height: 844 });
  46  |   await page.goto("/en/product");
  47  |   await expect(page.getByRole("heading", { level: 1, name: /Baklava/i })).toBeVisible();
  48  | });
  49  | 
  50  | test("support faq matcher", async ({ page }) => {
  51  |   await page.goto("/en/support");
  52  |   await page.getByPlaceholder(/ask|question/i).fill("How do I track my order?");
  53  |   await page.getByRole("button", { name: /send/i }).click();
  54  |   await expect(page.locator("main")).toContainText(/track|order|number/i);
  55  | });
  56  | 
  57  | test("wholesale request", async ({ page }) => {
  58  |   await signInCustomer(page)
  59  |   await page.goto("/en/wholesale/request");
  60  |   await page.getByPlaceholder("First name").fill("Reza");
  61  |   await page.getByPlaceholder("Company").fill("Shirin Co");
  62  |   await page.locator("input[type=email]").fill("reza.e2e@example.com");
  63  |   await page.getByPlaceholder("Phone").fill("021111");
  64  |   await page.getByTestId('request-next').click()
  65  |   await expect(page.getByTestId("loc-country").locator("option[value=IR]")).toHaveCount(1, { timeout: 15000 });
  66  |   await page.getByTestId("loc-country").selectOption("IR");
  67  |   await page.getByTestId("loc-province").selectOption("tehran");
  68  |   await expect(page.getByTestId("loc-city")).toBeEnabled();
  69  |   await page.getByTestId("loc-city").selectOption({ index: 1 });
  70  |   await page.getByPlaceholder("Address").fill("Tehran warehouse");
  71  |   await page.getByTestId('request-next').click()
  72  |   await page.getByTestId('request-next').click()
  73  |   await page.getByRole("button", { name: /submit/i }).click();
  74  |   await expect(page.getByText(/request was submitted|Request received/i)).toBeVisible();
  75  | });
  76  | 
  77  | test("product packaging options are selectable", async ({ page }) => {
  78  |   await page.goto("/en/product");
  79  |   const firstPack = page.getByTestId("packaging-select-trigger");
  80  |   await expect(firstPack).toBeVisible();
  81  |   await expect(firstPack).toHaveAttribute("aria-checked", "true");
  82  |   const options = page.getByRole("radio", { name: /.+/ });
  83  |   const count = await options.count();
  84  |   if (count > 1) {
  85  |     await options.nth(1).click();
  86  |     await expect(options.nth(1)).toHaveAttribute("aria-checked", "true");
  87  |   }
  88  | });
  89  | 
  90  | test("location combobox uses a searchable custom panel", async ({ page }) => {
  91  |   await signInCustomer(page);
  92  |   await page.goto("/en/wholesale/request");
  93  |   await page.getByTestId('request-next').click()
  94  |   await expect(page.getByTestId("loc-country").locator("option[value=IR]")).toHaveCount(1, { timeout: 15000 });
> 95  |   await page.getByTestId("loc-country-trigger").click();
      |                                                 ^ Error: locator.click: Test timeout of 75000ms exceeded.
  96  |   const panel = page.getByTestId("app-select-panel");
  97  |   await expect(panel).toBeVisible();
  98  |   await expect(panel.locator("input[type=search]")).toBeVisible();
  99  |   await panel.locator("input[type=search]").fill("turk");
  100 |   await expect(panel.locator(".app-select-option").first()).toContainText(/Türk|Turk/i);
  101 | });
  102 | 
  103 | test("retail checkout with receipt", async ({ page }) => {
  104 |   await signInCustomer(page);
  105 |   await page.evaluate(() => localStorage.removeItem("damghan-cart"));
  106 |   await page.goto("/en/product");
  107 |   await expect(page.getByRole("heading", { level: 1, name: /Baklava/i })).toBeVisible();
  108 |   await page.getByTestId("add-to-cart").click();
  109 |   await expect(page).toHaveURL(/cart/, { timeout: 15000 });
  110 |   await expect(page.getByTestId("cart-checkout")).toBeVisible({ timeout: 15000 });
  111 |   await page.getByTestId("cart-checkout").click();
  112 |   await page.getByPlaceholder("First name").fill("Ali");
  113 |   await page.getByPlaceholder("Last name").fill("Rezaei");
  114 |   await page.locator("input[type=email]").fill("ali.e2e@example.com");
  115 |   await page.getByPlaceholder("Phone").fill("09120000000");
  116 |   await page.locator("select[name=shipping]").selectOption("iran-standard")
  117 |   await expect(page.getByTestId("loc-province")).toBeVisible({ timeout: 15000 });
  118 |   await page.getByTestId("loc-province").selectOption("tehran");
  119 |   await expect(page.getByTestId("loc-city")).toBeEnabled();
  120 |   await page.getByTestId("loc-city").selectOption({ index: 1 });
  121 |   await page.getByPlaceholder("Address").fill("Valiasr 12");
  122 |   await page.locator("#checkout-field-postal_code").fill("1234567890");
  123 |   await expect(page.getByTestId("checkout-card-number")).toBeVisible({ timeout: 30000 });
  124 |   await page.locator("input[name=reference]").fill("QA-" + Date.now())
  125 |   await page.locator("input[name=paid_on]").fill(new Date().toISOString().slice(0,10))
  126 |   await page.locator("#checkout-receipt input[type=file]").setInputFiles({
  127 |     name: "receipt.png",
  128 |     mimeType: "image/png",
  129 |     buffer: Buffer.from("89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c020000000b4944415478da6364f80f00010501012718e3660000000049454e44ae426082","hex"),
  130 |   });
  131 |   await page.getByTestId("terms-consent").check()
  132 |   await page.getByRole("button", { name: /Place order|Submit receipt|Pay/i }).click();
  133 |   await page.waitForURL(/confirmation/, { timeout: 15000 })
  134 |   await expect(page.getByTestId("receipt-received")).toBeAttached()
  135 | })
  136 | 
```