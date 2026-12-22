# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: negotiation.spec.ts >> smart entry routes personal, business and export in en
- Location: tests\e2e\negotiation.spec.ts:56:3

# Error details

```
Error: expect(locator).toHaveCount(expected) failed

Locator:  getByTestId('entry-country').locator('option[value=TR]')
Expected: 1
Received: 0
Timeout:  5000ms

Call log:
  - Expect "toHaveCount" with timeout 5000ms
  - waiting for getByTestId('entry-country').locator('option[value=TR]')
    13 × locator resolved to 0 elements
       - unexpected value "0"

```

# Page snapshot

```yaml
- generic [ref=e3]:
  - link "Skip to content" [ref=e4] [cursor=pointer]:
    - /url: "#main"
  - banner [ref=e5]:
    - generic [ref=e6]:
      - link "Negin Sabz Iran" [ref=e7] [cursor=pointer]:
        - /url: /en
      - navigation "Main" [ref=e9]:
        - link "Baklava" [ref=e10] [cursor=pointer]:
          - /url: /en/product
        - link "Wholesale" [ref=e11] [cursor=pointer]:
          - /url: /en/wholesale
        - link "Export" [ref=e12] [cursor=pointer]:
          - /url: /en/export
        - link "Journal" [ref=e13] [cursor=pointer]:
          - /url: /en/articles
        - link "About" [ref=e14] [cursor=pointer]:
          - /url: /en/about
      - generic [ref=e15]:
        - button "Appearance" [ref=e17] [cursor=pointer]
        - link "Cart" [ref=e21] [cursor=pointer]:
          - /url: /en/cart
        - link "Sign in" [ref=e25] [cursor=pointer]:
          - /url: /en/login
  - main [ref=e29]:
    - region [ref=e30]:
      - paragraph [ref=e31]: Negin Sabz Iran
      - heading "A little indulgence. A world of possibilities." [level=2] [ref=e32]
      - paragraph [ref=e33]: How would you like to enjoy Damghan baklava?
      - generic [ref=e34]:
        - button "01 For yourself & gifting A treat for your table, or a thoughtful gift." [active] [ref=e35] [cursor=pointer]:
          - text: "01"
          - strong [ref=e36]: For yourself & gifting
          - generic [ref=e37]: A treat for your table, or a thoughtful gift.
        - button "02 For your business For cafés, retailers and distributors." [ref=e38] [cursor=pointer]:
          - text: "02"
          - strong [ref=e39]: For your business
          - generic [ref=e40]: For cafés, retailers and distributors.
        - button "03 Export & trade partnerships A considered route to international markets." [ref=e41] [cursor=pointer]:
          - text: "03"
          - strong [ref=e42]: Export & trade partnerships
          - generic [ref=e43]: A considered route to international markets.
  - contentinfo [ref=e44]:
    - generic [ref=e46]:
      - generic [ref=e47]:
        - link "Negin Sabz Iran" [ref=e48] [cursor=pointer]:
          - /url: /en
        - paragraph [ref=e50]: A Taste of Authentic Iran
        - paragraph [ref=e51]: Damghan baklava with pistachio and almond — for the table, gifting, and the world.
      - navigation "Explore" [ref=e52]:
        - paragraph [ref=e53]: Explore
        - list [ref=e54]:
          - listitem [ref=e55]:
            - link "Home" [ref=e56] [cursor=pointer]:
              - /url: /en
          - listitem [ref=e57]:
            - link "Sales terms and customer rights" [ref=e58] [cursor=pointer]:
              - /url: /en/terms
          - listitem [ref=e59]:
            - link "About" [ref=e60] [cursor=pointer]:
              - /url: /en/about
          - listitem [ref=e61]:
            - link "Journal" [ref=e62] [cursor=pointer]:
              - /url: /en/articles
          - listitem [ref=e63]:
            - link "Contact" [ref=e64] [cursor=pointer]:
              - /url: /en/contact
          - listitem [ref=e65]:
            - link "Support" [ref=e66] [cursor=pointer]:
              - /url: /en/support
      - navigation "Shop" [ref=e67]:
        - paragraph [ref=e68]: Shop
        - list [ref=e69]:
          - listitem [ref=e70]:
            - link "Baklava" [ref=e71] [cursor=pointer]:
              - /url: /en/product
          - listitem [ref=e72]:
            - link "Cart" [ref=e73] [cursor=pointer]:
              - /url: /en/cart
          - listitem [ref=e74]:
            - link "Track order" [ref=e75] [cursor=pointer]:
              - /url: /en/track-order
      - navigation "Services" [ref=e76]:
        - paragraph [ref=e77]: Services
        - list [ref=e78]:
          - listitem [ref=e79]:
            - link "Wholesale" [ref=e80] [cursor=pointer]:
              - /url: /en/wholesale
          - listitem [ref=e81]:
            - link "Export" [ref=e82] [cursor=pointer]:
              - /url: /en/export
    - generic [ref=e84]:
      - paragraph [ref=e85]:
        - generic [ref=e86]: © 2026
        - generic [ref=e87]: Negin Sabz Iran. All rights reserved.
      - link "IP Geolocation by DB-IP" [ref=e88] [cursor=pointer]:
        - /url: https://db-ip.com
```

# Test source

```ts
  1   | import { test, expect } from '@playwright/test'
  2   | import { signInCustomer } from './helpers/auth'
  3   | test.use({permissions:['microphone'],launchOptions:{args:['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']}})
  4   | 
  5   | test.skip(process.env.SALES_SANDBOX !== '1', 'Requires isolated QA database')
  6   | const api = process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:18021'
  7   | 
  8   | test('private two-party room: live text, counterproposal, approvals and proforma', async ({page,browser,baseURL}) => {
  9   |   test.setTimeout(120000)
  10  |   const admin = await browser.newPage({baseURL})
  11  |   try {
  12  |     await signInCustomer(page)
  13  |     const token = await page.evaluate(() => localStorage.getItem('damghan-access'))
  14  |     const created = await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({name:'QA Buyer',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
  15  |     expect(created.ok).toBe(true)
  16  |     const request = await created.json()
  17  |     const path = '/en/negotiations/wholesale/'+request.id
  18  |     await page.goto(path)
  19  |     await signInCustomer(admin,'admin@damghan.com','AdminPass123!')
  20  |     await admin.goto(path)
  21  |     await expect(page.getByRole('heading',{name:'Your private trade room'})).toBeVisible()
  22  |     await page.getByTestId('neg-message').fill('QA discussion: 5 kg, full payment. <b>literal text</b>')
  23  |     await page.getByRole('button',{name:'Send message',exact:true}).click()
  24  |     await expect(admin.getByRole('log')).toContainText('5 kg, full payment')
  25  |     await expect(admin.getByRole('log').locator('b')).toHaveCount(0)
  26  |     await page.getByRole('button',{name:'New proposal',exact:true}).click()
  27  |     const dialog = page.getByTestId('admin-dialog')
  28  |     await dialog.locator('[name=unit_price]').fill('1200000')
  29  |     await dialog.locator('[name=shipping]').fill('100000')
  30  |     await dialog.getByRole('button',{name:'Submit',exact:true}).click()
  31  |     await expect(dialog).toHaveCount(0)
  32  |     await expect(admin.getByRole('button',{name:'Use as counterproposal'})).toBeVisible()
  33  |     await admin.getByRole('button',{name:'Use as counterproposal'}).click()
  34  |     await admin.getByTestId('admin-dialog').locator('[name=shipping]').fill('150000')
  35  |     await admin.getByTestId('admin-dialog').locator('[name=quantity]').fill('2')
  36  |     await admin.getByTestId('admin-dialog').getByRole('button',{name:'Submit',exact:true}).click()
  37  |     await expect(page.getByText('Replaced by a newer version')).toBeVisible()
  38  |     const approval = page.waitForResponse(r => r.url().endsWith('/decisions') && r.request().method()==='POST')
  39  |     await page.getByRole('button',{name:'Approve this exact version'}).click()
  40  |     expect((await approval).status()).toBe(200)
  41  |     const currentAdmin = admin.locator('article').filter({has:admin.getByText('Version 2 · Seller',{exact:true})})
  42  |     await expect(currentAdmin).toHaveCount(1)
  43  |     await expect(currentAdmin.getByText(/Buyer approval/)).not.toContainText('Awaiting approval')
  44  |     const sellerApproval = admin.waitForResponse(r => r.url().endsWith('/decisions') && r.request().method()==='POST')
  45  |     await admin.getByRole('button',{name:'Approve this exact version'}).click()
  46  |     expect((await sellerApproval).status()).toBe(200)
  47  |     await expect(page.getByText('Agreed by both parties')).toBeVisible()
  48  |     await admin.getByRole('checkbox').check()
  49  |     await admin.getByRole('button',{name:'Issue agreed proforma'}).click()
  50  |     await expect(admin).toHaveURL(/\/invoices\//)
  51  |     await expect(page.getByText('Agreement frozen', {exact:false})).toBeVisible()
  52  |   } finally { await admin.close() }
  53  | })
  54  | 
  55  | for (const locale of ['fa','en','ar','tr']) {
  56  |   test('smart entry routes personal, business and export in '+locale, async ({page}) => {
  57  |     const prefix = locale === 'fa' ? '' : '/'+locale
  58  |     await page.goto(prefix+'/shop')
  59  |     await expect(page.locator('html')).toHaveAttribute('dir',['fa','ar'].includes(locale)?'rtl':'ltr')
  60  |     const choices = page.locator('button[aria-pressed]')
  61  |     await expect(choices).toHaveCount(3)
  62  |     await choices.nth(0).click()
> 63  |     await expect(page.getByTestId('entry-country').locator('option[value=TR]')).toHaveCount(1)
      |                                                                                 ^ Error: expect(locator).toHaveCount(expected) failed
  64  |     await page.getByTestId('entry-country').selectOption('TR')
  65  |     await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/channel=retail/)
  66  |     await choices.nth(1).click()
  67  |     await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/wholesale\/request/)
  68  |     await choices.nth(2).click()
  69  |     await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/export\/request/)
  70  |     expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
  71  |   })
  72  | }
  73  | 
  74  | test.describe('self-hosted voice', () => {
  75  |   test('two browsers exchange real audio RTP through the QA SFU', async ({page,browser,baseURL}) => {
  76  |     test.setTimeout(120000)
  77  |     const context = await browser.newContext({baseURL,permissions:['microphone']})
  78  |     const admin = await context.newPage()
  79  |     const spy = () => {
  80  |       const original = window.RTCPeerConnection
  81  |       ;(window as any).__qaPeers = []
  82  |       window.RTCPeerConnection = new Proxy(original,{construct(target,args){const peer = new target(...args); (window as any).__qaPeers.push(peer); return peer}})
  83  |     }
  84  |     await page.context().addInitScript(spy); await context.addInitScript(spy)
  85  |     try {
  86  |       await signInCustomer(page)
  87  |       const token = await page.evaluate(() => localStorage.getItem('damghan-access'))
  88  |       const result = await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({name:'Voice QA',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
  89  |       expect(result.ok).toBe(true)
  90  |       const row = await result.json()
  91  |       const path='/en/negotiations/wholesale/'+row.id
  92  |       await page.goto(path)
  93  |       await signInCustomer(admin,'admin@damghan.com','AdminPass123!'); await admin.goto(path)
  94  |       await page.getByRole('button',{name:'Join voice call',exact:true}).click()
  95  |       await admin.getByRole('button',{name:'Join voice call',exact:true}).click()
  96  |       await expect(page.getByText('Both parties connected',{exact:true})).toBeVisible({timeout:30000})
  97  |       await expect(admin.getByText('Both parties connected',{exact:true})).toBeVisible({timeout:30000})
  98  |       for (const target of [page,admin]) {
  99  |         await expect.poll(() => target.evaluate(async () => {
  100 |           let bytes=0
  101 |           for (const peer of (window as any).__qaPeers || []) for (const stat of (await peer.getStats()).values()) if (stat.type==='inbound-rtp' && stat.kind==='audio') bytes+=stat.bytesReceived || 0
  102 |           return bytes
  103 |         }),{timeout:30000}).toBeGreaterThan(0)
  104 |       }
  105 |       await page.getByRole('button',{name:'Mute microphone',exact:true}).click()
  106 |       await expect(page.getByRole('button',{name:'Unmute microphone',exact:true})).toHaveAttribute('aria-pressed','true')
  107 |       await page.getByRole('button',{name:'Leave call',exact:true}).click()
  108 |       await expect(page.getByRole('button',{name:'Join voice call',exact:true})).toBeVisible()
  109 |     } finally { await context.close() }
  110 |   })
  111 | })
  112 | 
```