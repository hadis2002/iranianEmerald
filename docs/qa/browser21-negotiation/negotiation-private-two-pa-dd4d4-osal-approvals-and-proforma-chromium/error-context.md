# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: negotiation.spec.ts >> private two-party room: live text, counterproposal, approvals and proforma
- Location: frontend\tests\e2e\negotiation.spec.ts:7:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByText('Agreed by both parties')
Expected: visible
Timeout: 5000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" with timeout 5000ms
  - waiting for getByText('Agreed by both parties')

```

```yaml
- link "Skip to content":
  - /url: "#main"
- banner:
  - link "Negin Sabz Iran":
    - /url: /en
  - navigation "Main":
    - link "Baklava":
      - /url: /en/product
    - link "Wholesale":
      - /url: /en/wholesale
    - link "Export":
      - /url: /en/export
    - link "Journal":
      - /url: /en/articles
    - link "About":
      - /url: /en/about
  - button "Appearance"
  - link "Cart":
    - /url: /en/cart
  - button "Notifications": "1"
  - button "L Leila Karimi"
- main:
  - main:
    - paragraph: Negin Sabz Iran · WS-261221-414760
    - heading "Your private trade room" [level=1]
    - paragraph: Shape the details together. Every proposal keeps its own history.
    - status: ● Live updates connected
    - link "My orders":
      - /url: /en/orders
    - region "Conversation":
      - heading "Conversation" [level=2]
      - log:
        - article:
          - strong: Buyer
          - time: Dec 21, 2026 · 14:14
          - paragraph: "QA discussion: 5 kg, full payment. <b>literal text</b>"
      - text: Write a message
      - textbox "Write a message"
      - text: Original language
      - combobox "Original language":
        - option "Automatic / original" [selected]
        - option "FA"
        - option "EN"
        - option "AR"
        - option "TR"
      - button "Send message" [disabled]
      - group: Attach PDF or image · Suggest a meeting
    - region "Formal proposals":
      - heading "Formal proposals" [level=2]
      - button "New proposal"
      - article:
        - strong: Version 2 · Seller
        - text: Proposed
        - paragraph: 6,150,000 IRR
        - paragraph: 1 × 5 kg · Valid until Jan 4, 2027 · 14:14
        - term: Price per kg
        - definition: 1,200,000 IRR
        - term: Packaging per unit
        - definition: 0 IRR
        - term: Shipping
        - definition: 150,000 IRR
        - term: Other charges
        - definition: 0 IRR
        - group: Changes from the previous version
        - paragraph: ✓ Buyer approval · Dec 21, 2026 · 14:14
        - paragraph: ○ Seller approval · Awaiting approval
        - button "Approve this exact version" [disabled]
        - button "Reject proposal"
        - button "Use as counterproposal"
      - article:
        - strong: Version 1 · Buyer
        - text: Replaced by a newer version
        - paragraph: 6,100,000 IRR
        - paragraph: 1 × 5 kg · Valid until Jan 4, 2027 · 14:14
        - term: Price per kg
        - definition: 1,200,000 IRR
        - term: Packaging per unit
        - definition: 0 IRR
        - term: Shipping
        - definition: 100,000 IRR
        - term: Other charges
        - definition: 0 IRR
        - paragraph: ○ Buyer approval · Awaiting approval
        - paragraph: ○ Seller approval · Awaiting approval
    - paragraph: Only you and authorised store staff can access this room. Messages and proposals are retained with the trade record. Contact support for privacy and retention requests.
    - paragraph: Voice calls and AI assistance are not configured. Text negotiation and proposals remain available.
- contentinfo:
  - link "Negin Sabz Iran":
    - /url: /en
  - paragraph: A Taste of Authentic Iran
  - paragraph: Damghan baklava with pistachio and almond — for the table, gifting, and the world.
  - navigation "Explore":
    - paragraph: Explore
    - list:
      - listitem:
        - link "Home":
          - /url: /en
      - listitem:
        - link "Sales terms and customer rights":
          - /url: /en/terms
      - listitem:
        - link "About":
          - /url: /en/about
      - listitem:
        - link "Journal":
          - /url: /en/articles
      - listitem:
        - link "Contact":
          - /url: /en/contact
      - listitem:
        - link "Support":
          - /url: /en/support
  - navigation "Shop":
    - paragraph: Shop
    - list:
      - listitem:
        - link "Baklava":
          - /url: /en/product
      - listitem:
        - link "Cart":
          - /url: /en/cart
      - listitem:
        - link "Track order":
          - /url: /en/track-order
  - navigation "Services":
    - paragraph: Services
    - list:
      - listitem:
        - link "Wholesale":
          - /url: /en/wholesale
      - listitem:
        - link "Export":
          - /url: /en/export
  - navigation "Your account":
    - paragraph: Your account
    - list:
      - listitem:
        - link "My orders":
          - /url: /en/orders
      - listitem:
        - link "Account":
          - /url: /en/account
      - listitem:
        - link "Tickets":
          - /url: /en/tickets
  - paragraph: 2026 Negin Sabz Iran. All rights reserved.
  - link "IP Geolocation by DB-IP":
    - /url: https://db-ip.com
- button "Quick access":
  - img
  - text: Quick access
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test'
  2  | import { signInCustomer } from './helpers/auth'
  3  | 
  4  | test.skip(process.env.SALES_SANDBOX !== '1', 'Requires isolated QA database')
  5  | const api = process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:18021'
  6  | 
  7  | test('private two-party room: live text, counterproposal, approvals and proforma', async ({page,browser,baseURL}) => {
  8  |   test.setTimeout(120000)
  9  |   const admin = await browser.newPage({baseURL})
  10 |   try {
  11 |     await signInCustomer(page)
  12 |     const token = await page.evaluate(() => localStorage.getItem('damghan-access'))
  13 |     const created = await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({name:'QA Buyer',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
  14 |     expect(created.ok).toBe(true)
  15 |     const request = await created.json()
  16 |     const path = '/en/negotiations/wholesale/'+request.id
  17 |     await page.goto(path)
  18 |     await signInCustomer(admin,'admin@damghan.com','AdminPass123!')
  19 |     await admin.goto(path)
  20 |     await expect(page.getByRole('heading',{name:'Your private trade room'})).toBeVisible()
  21 |     await page.getByTestId('neg-message').fill('QA discussion: 5 kg, full payment. <b>literal text</b>')
  22 |     await page.getByRole('button',{name:'Send message',exact:true}).click()
  23 |     await expect(admin.getByRole('log')).toContainText('5 kg, full payment')
  24 |     await expect(admin.getByRole('log').locator('b')).toHaveCount(0)
  25 |     await page.getByRole('button',{name:'New proposal',exact:true}).click()
  26 |     const dialog = page.getByTestId('admin-dialog')
  27 |     await dialog.locator('[name=unit_price]').fill('1200000')
  28 |     await dialog.locator('[name=shipping]').fill('100000')
  29 |     await dialog.getByRole('button',{name:'Submit',exact:true}).click()
  30 |     await expect(dialog).toHaveCount(0)
  31 |     await expect(admin.getByRole('button',{name:'Use as counterproposal'})).toBeVisible()
  32 |     await admin.getByRole('button',{name:'Use as counterproposal'}).click()
  33 |     await admin.getByTestId('admin-dialog').locator('[name=shipping]').fill('150000')
  34 |     await admin.getByTestId('admin-dialog').getByRole('button',{name:'Submit',exact:true}).click()
  35 |     await expect(page.getByText('Replaced by a newer version')).toBeVisible()
  36 |     await page.getByRole('button',{name:'Approve this exact version'}).click()
  37 |     await admin.getByRole('button',{name:'Approve this exact version'}).click()
> 38 |     await expect(page.getByText('Agreed by both parties')).toBeVisible()
     |                                                            ^ Error: expect(locator).toBeVisible() failed
  39 |     await admin.getByRole('checkbox').check()
  40 |     await admin.getByRole('button',{name:'Issue agreed proforma'}).click()
  41 |     await expect(admin).toHaveURL(/\/invoices\//)
  42 |     await expect(page.getByText('Agreement frozen', {exact:false})).toBeVisible()
  43 |   } finally { await admin.close() }
  44 | })
  45 | 
  46 | for (const locale of ['fa','en','ar','tr']) {
  47 |   test('smart entry routes personal, business and export in '+locale, async ({page}) => {
  48 |     const prefix = locale === 'fa' ? '' : '/'+locale
  49 |     await page.goto(prefix+'/shop')
  50 |     await expect(page.locator('html')).toHaveAttribute('dir',['fa','ar'].includes(locale)?'rtl':'ltr')
  51 |     const choices = page.locator('button[aria-pressed]')
  52 |     await expect(choices).toHaveCount(3)
  53 |     await choices.nth(0).click()
  54 |     await expect(page.getByTestId('entry-country').locator('option[value=TR]')).toHaveCount(1)
  55 |     await page.getByTestId('entry-country').selectOption('TR')
  56 |     await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/channel=retail/)
  57 |     await choices.nth(1).click()
  58 |     await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/wholesale\/request/)
  59 |     await choices.nth(2).click()
  60 |     await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/export\/request/)
  61 |     expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
  62 |   })
  63 | }
  64 | 
```