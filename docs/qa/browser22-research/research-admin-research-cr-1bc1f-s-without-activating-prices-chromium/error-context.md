# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: research.spec.ts >> admin research creates, independently reviews and revises without activating prices
- Location: tests\e2e\research.spec.ts:5:1

# Error details

```
Error: expect(locator).toContainText(expected) failed

Locator: getByTestId('pricing-research').locator('article').filter({ has: getByTestId('pricing-research').getByRole('heading', { name: 'Synthetic QA comparison 1797942625183', exact: true }) })
Expected substring: "Awaiting review"
Timeout: 5000ms
Error: element(s) not found

Call log:
  - Expect "toContainText" with timeout 5000ms
  - waiting for getByTestId('pricing-research').locator('article').filter({ has: getByTestId('pricing-research').getByRole('heading', { name: 'Synthetic QA comparison 1797942625183', exact: true }) })

```

```yaml
- complementary:
  - paragraph: Studio
  - link "Back to website":
    - /url: /en
  - navigation:
    - link "Dashboard":
      - /url: /en/admin
    - link "Orders":
      - /url: /en/admin/orders
    - link "Customers":
      - /url: /en/admin/customers
    - link "Products":
      - /url: /en/admin/products
    - link "Pricing":
      - /url: /en/admin/pricing
    - link "Price history":
      - /url: /en/admin/pricing/history
    - link "Packaging":
      - /url: /en/admin/packaging
    - link "Shipping":
      - /url: /en/admin/shipping
    - link "Wholesale":
      - /url: /en/admin/wholesale
    - link "Export":
      - /url: /en/admin/export
    - link "Payments":
      - /url: /en/admin/payments
    - link "Tickets":
      - /url: /en/admin/tickets
    - link "Notifications":
      - /url: /en/admin/notifications
    - link "FAQ":
      - /url: /en/admin/faq
    - link "Articles":
      - /url: /en/admin/articles
    - link "Categories":
      - /url: /en/admin/categories
    - link "Pages":
      - /url: /en/admin/pages
    - link "Homepage":
      - /url: /en/admin/homepage
    - link "Users":
      - /url: /en/admin/users
    - link "Roles":
      - /url: /en/admin/roles
    - link "Permissions":
      - /url: /en/admin/roles
    - link "Email":
      - /url: /en/admin/email
    - link "Settings":
      - /url: /en/admin/settings
    - link "Audit logs":
      - /url: /en/admin/audit
  - button "Sign out"
- banner:
  - link "Back to website":
    - /url: /en
  - text: admin@damghan.com
- main:
  - heading "Pricing" [level=1]
  - combobox:
    - option "Iran retail · IRR" [selected]
    - option "International retail · USD"
    - option "Iran wholesale · IRR"
    - option "International wholesale · USD"
    - option "Export · USD"
  - textbox "New active price"
  - text: Starts at (local time)
  - textbox "Starts at (local time)"
  - text: Ends at (optional)
  - textbox "Ends at (optional)"
  - textbox "Note"
  - button "Create"
  - textbox "Search"
  - list:
    - listitem: Retail · 1800000.00 IRR · Active · 2026-12-21T10:39:32.026143+00:00
  - heading "Market research proposals" [level=2]
  - paragraph: Dated comparisons are research, not current supplier quotes. Approval records a review only; selling prices, packaging and shipping charges stay unchanged. Confirm a written quote and use the separate pricing form to publish a price.
  - heading "New or revised proposal" [level=3]
  - text: Title
  - textbox "Title": Synthetic QA comparison 1797942625183
  - text: Subject
  - combobox "Subject":
    - option "Product"
    - option "Packaging"
    - option "Comparison" [selected]
    - option "Shipping"
    - option "Exchange rate"
  - text: Observed amount
  - spinbutton "Observed amount": "123"
  - text: Currency
  - combobox "Currency":
    - option "IRR" [selected]
    - option "USD"
    - option "EUR"
    - option "TRY"
    - option "AED"
  - text: Unit
  - combobox "Unit":
    - option "Per kilogram"
    - option "Per item" [selected]
    - option "Per shipment"
    - option "Per unit"
  - text: Minimum quantity (optional)
  - spinbutton "Minimum quantity (optional)"
  - text: Observation date
  - textbox "Observation date": 2026-01-01
  - text: Public source URL
  - textbox "Public source URL": https://example.com/qa-reference
  - text: Scope, exclusions and evidence
  - textbox "Scope, exclusions and evidence": Synthetic test fixture; not an actual supplier price.
  - button "Save proposal"
  - article:
    - heading "Printed hardbox 20 × 20 × 5 cm, 1,000 units" [level=3]
    - paragraph: Packaging · 860000 IRR / Per item · Awaiting review
    - paragraph:
      - text: "Observation date:"
      - time: 2026-12-13
      - text: "· Minimum quantity (optional): 1000"
    - link "https://rayan-graphic.com/هاردباکس/":
      - /url: https://rayan-graphic.com/هاردباکس/
    - paragraph: Previously observed public supplier table, documented in docs/RESEARCH.fa.md. Outer box only. Food-contact liner, tooling, tax and delivery are not verified. Obtain a current written supplier quotation. This is not a Damghan baklava selling price.
    - text: Review rationale
    - textbox "Review rationale"
    - checkbox "I checked the source, date, unit and scope"
    - text: I checked the source, date, unit and scope
    - button "Approve research" [disabled]
    - button "Reject research" [disabled]
    - button "Revise as a new proposal"
  - article:
    - heading "Unprinted hardbox 20 × 20 × 5 cm, 1,000 units" [level=3]
    - paragraph: Packaging · 770000 IRR / Per item · Awaiting review
    - paragraph:
      - text: "Observation date:"
      - time: 2026-12-13
      - text: "· Minimum quantity (optional): 1000"
    - link "https://rayan-graphic.com/هاردباکس/":
      - /url: https://rayan-graphic.com/هاردباکس/
    - paragraph: Historical observed supplier comparison, not reverified on 2026-12-22 because the source was inaccessible during this run. Obtain a current quotation and confirm dimensions, materials and food-contact compliance before using any cost. No active catalog price is changed.
    - text: Review rationale
    - textbox "Review rationale"
    - checkbox "I checked the source, date, unit and scope"
    - text: I checked the source, date, unit and scope
    - button "Approve research" [disabled]
    - button "Reject research" [disabled]
    - button "Revise as a new proposal"
  - article:
    - heading "Synthetic QA comparison 1797942625183" [level=3]
    - paragraph: Comparison · 123 IRR / Per item · Awaiting review
    - paragraph:
      - text: "Observation date:"
      - time: 2026-01-01
    - link "https://example.com/qa-reference":
      - /url: https://example.com/qa-reference
    - paragraph: Synthetic test fixture; not an actual supplier price.
    - text: Review rationale
    - textbox "Review rationale"
    - checkbox "I checked the source, date, unit and scope"
    - text: I checked the source, date, unit and scope
    - button "Approve research" [disabled]
    - button "Reject research" [disabled]
    - button "Revise as a new proposal"
```

# Test source

```ts
  1  | import {test,expect} from '@playwright/test'
  2  | import {signInCustomer} from './helpers/auth'
  3  | 
  4  | test.skip(process.env.SALES_SANDBOX!=='1','Requires isolated QA database')
  5  | test('admin research creates, independently reviews and revises without activating prices',async({page})=>{
  6  |   await signInCustomer(page,'admin@damghan.com','AdminPass123!')
  7  |   await page.goto('/en/admin/pricing')
  8  |   const panel=page.getByTestId('pricing-research')
  9  |   await expect(panel.getByRole('heading',{name:'Market research proposals'})).toBeVisible()
  10 |   const title='Synthetic QA comparison '+Date.now()
  11 |   await panel.getByLabel('Title',{exact:true}).fill(title)
  12 |   await panel.getByLabel('Observed amount',{exact:true}).fill('123')
  13 |   await panel.getByLabel('Observation date',{exact:true}).fill('2026-01-01')
  14 |   await panel.getByLabel('Public source URL',{exact:true}).fill('https://example.com/qa-reference')
  15 |   await panel.getByLabel('Scope, exclusions and evidence',{exact:true}).fill('Synthetic test fixture; not an actual supplier price.')
  16 |   const saved=page.waitForResponse(r=>r.url().endsWith('/admin/research')&&r.request().method()==='POST')
  17 |   await panel.getByRole('button',{name:'Save proposal',exact:true}).click()
  18 |   expect((await saved).status()).toBe(200)
  19 |   const row=panel.locator('article').filter({has:panel.getByRole('heading',{name:title,exact:true})})
> 20 |   await expect(row).toContainText('Awaiting review')
     |                     ^ Error: expect(locator).toContainText(expected) failed
  21 |   await expect(row.getByRole('button',{name:'Approve research',exact:true})).toBeDisabled()
  22 |   await row.getByLabel('Review rationale').fill('Reviewed QA fixture, not an active sale price.')
  23 |   await row.getByRole('checkbox').check()
  24 |   const reviewed=page.waitForResponse(r=>r.url().endsWith('/review')&&r.request().method()==='POST')
  25 |   await row.getByRole('button',{name:'Approve research',exact:true}).click()
  26 |   expect((await reviewed).status()).toBe(200)
  27 |   await expect(row).toContainText('Research approved')
  28 |   await expect(row.getByRole('button',{name:'Approve research',exact:true})).toHaveCount(0)
  29 |   await row.getByRole('button',{name:'Revise as a new proposal'}).click()
  30 |   await expect(panel.getByLabel('Title',{exact:true})).toHaveValue(title)
  31 |   await expect(panel.getByLabel('Observed amount',{exact:true})).toHaveValue('123')
  32 |   // Research review never silently fills or submits the authoritative pricing form.
  33 |   await expect(page.getByPlaceholder('New price')).toHaveValue('')
  34 | })
  35 | 
  36 | for(const locale of ['fa','en','ar','tr'])for(const mode of ['light','dark'])test('research responsive '+locale+' '+mode,async({page,context},info)=>{
  37 |   await signInCustomer(page,'admin@damghan.com','AdminPass123!')
  38 |   await context.addCookies([{name:'damghan-lang',value:locale,url:info.project.use.baseURL as string}])
  39 |   await page.evaluate(value=>localStorage.setItem('damghan-theme',value),mode)
  40 |   await page.setViewportSize({width:mode==='light'?390:1024,height:900})
  41 |   await page.goto((locale==='fa'?'':'/'+locale)+'/admin/pricing')
  42 |   const panel=page.getByTestId('pricing-research')
  43 |   await expect(panel.locator('article').first()).toBeVisible()
  44 |   await expect(page.locator('html')).toHaveClass(new RegExp(mode))
  45 |   await expect(page.locator('html')).toHaveAttribute('dir',['fa','ar'].includes(locale)?'rtl':'ltr')
  46 |   expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(2)
  47 |   expect(await panel.innerText()).not.toMatch(/research\.[a-zA-Z]+/)
  48 |   await panel.screenshot({path:info.outputPath(`research-${locale}-${mode}.png`)})
  49 | })
  50 | 
```