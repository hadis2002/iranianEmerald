# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: negotiation.spec.ts >> smart entry routes personal, business and export in tr
- Location: tests\e2e\negotiation.spec.ts:55:3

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
  - link "İçeriğe geç" [ref=e4] [cursor=pointer]:
    - /url: "#main"
  - banner [ref=e5]:
    - generic [ref=e6]:
      - link "Negin Sabz Iran" [ref=e7] [cursor=pointer]:
        - /url: /tr
      - navigation "Main" [ref=e9]:
        - link "Baklava" [ref=e10] [cursor=pointer]:
          - /url: /tr/product
        - link "Toptan" [ref=e11] [cursor=pointer]:
          - /url: /tr/wholesale
        - link "İhracat" [ref=e12] [cursor=pointer]:
          - /url: /tr/export
        - link "Dergi" [ref=e13] [cursor=pointer]:
          - /url: /tr/articles
        - link "Hakkımızda" [ref=e14] [cursor=pointer]:
          - /url: /tr/about
      - generic [ref=e15]:
        - button "Görünüm" [ref=e17] [cursor=pointer]
        - link "Sepet" [ref=e21] [cursor=pointer]:
          - /url: /tr/cart
        - link "Giriş" [ref=e25] [cursor=pointer]:
          - /url: /tr/login
  - main [ref=e29]:
    - region [ref=e30]:
      - paragraph [ref=e31]: Negin Sabz Iran
      - heading "Küçük bir keyif, büyük olasılıklar" [level=2] [ref=e32]
      - paragraph [ref=e33]: Damghan baklavasını nasıl almak istersiniz?
      - generic [ref=e34]:
        - button "01 Kendiniz ve hediyeler için Sofranız için tatlı veya özel bir hediye." [active] [ref=e35] [cursor=pointer]:
          - text: "01"
          - strong [ref=e36]: Kendiniz ve hediyeler için
          - generic [ref=e37]: Sofranız için tatlı veya özel bir hediye.
        - button "02 İşletmeniz için Kafeler, mağazalar ve dağıtıcılar için." [ref=e38] [cursor=pointer]:
          - text: "02"
          - strong [ref=e39]: İşletmeniz için
          - generic [ref=e40]: Kafeler, mağazalar ve dağıtıcılar için.
        - button "03 İhracat ve ticari ortaklık Uluslararası pazarlara özenli bir yol." [ref=e41] [cursor=pointer]:
          - text: "03"
          - strong [ref=e42]: İhracat ve ticari ortaklık
          - generic [ref=e43]: Uluslararası pazarlara özenli bir yol.
  - contentinfo [ref=e44]:
    - generic [ref=e46]:
      - generic [ref=e47]:
        - link "Negin Sabz Iran" [ref=e48] [cursor=pointer]:
          - /url: /tr
        - paragraph [ref=e50]: Otantik İran'ın tadı
        - paragraph [ref=e51]: Antep fıstığı ve bademli Damgan baklavası — sofraya, hediyeye ve dünyaya.
      - navigation "Keşfet" [ref=e52]:
        - paragraph [ref=e53]: Keşfet
        - list [ref=e54]:
          - listitem [ref=e55]:
            - link "Ana sayfa" [ref=e56] [cursor=pointer]:
              - /url: /tr
          - listitem [ref=e57]:
            - link "Satış koşulları ve müşteri hakları" [ref=e58] [cursor=pointer]:
              - /url: /tr/terms
          - listitem [ref=e59]:
            - link "Hakkımızda" [ref=e60] [cursor=pointer]:
              - /url: /tr/about
          - listitem [ref=e61]:
            - link "Dergi" [ref=e62] [cursor=pointer]:
              - /url: /tr/articles
          - listitem [ref=e63]:
            - link "İletişim" [ref=e64] [cursor=pointer]:
              - /url: /tr/contact
          - listitem [ref=e65]:
            - link "Destek" [ref=e66] [cursor=pointer]:
              - /url: /tr/support
      - navigation "Alışveriş" [ref=e67]:
        - paragraph [ref=e68]: Alışveriş
        - list [ref=e69]:
          - listitem [ref=e70]:
            - link "Baklava" [ref=e71] [cursor=pointer]:
              - /url: /tr/product
          - listitem [ref=e72]:
            - link "Sepet" [ref=e73] [cursor=pointer]:
              - /url: /tr/cart
          - listitem [ref=e74]:
            - link "Sipariş takip" [ref=e75] [cursor=pointer]:
              - /url: /tr/track-order
      - navigation "Hizmetler" [ref=e76]:
        - paragraph [ref=e77]: Hizmetler
        - list [ref=e78]:
          - listitem [ref=e79]:
            - link "Toptan" [ref=e80] [cursor=pointer]:
              - /url: /tr/wholesale
          - listitem [ref=e81]:
            - link "İhracat" [ref=e82] [cursor=pointer]:
              - /url: /tr/export
    - generic [ref=e84]:
      - paragraph [ref=e85]:
        - generic [ref=e86]: © 2026
        - generic [ref=e87]: Negin Sabz Iran. Tüm hakları saklıdır.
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
  35  |     await admin.getByTestId('admin-dialog').getByRole('button',{name:'Submit',exact:true}).click()
  36  |     await expect(page.getByText('Replaced by a newer version')).toBeVisible()
  37  |     const approval = page.waitForResponse(r => r.url().endsWith('/decisions') && r.request().method()==='POST')
  38  |     await page.getByRole('button',{name:'Approve this exact version'}).click()
  39  |     expect((await approval).status()).toBe(200)
  40  |     const currentAdmin = admin.locator('article').filter({has:admin.getByText('Version 2 · Seller',{exact:true})})
  41  |     await expect(currentAdmin).toHaveCount(1)
  42  |     await expect(currentAdmin.getByText(/Buyer approval/)).not.toContainText('Awaiting approval')
  43  |     const sellerApproval = admin.waitForResponse(r => r.url().endsWith('/decisions') && r.request().method()==='POST')
  44  |     await admin.getByRole('button',{name:'Approve this exact version'}).click()
  45  |     expect((await sellerApproval).status()).toBe(200)
  46  |     await expect(page.getByText('Agreed by both parties')).toBeVisible()
  47  |     await admin.getByRole('checkbox').check()
  48  |     await admin.getByRole('button',{name:'Issue agreed proforma'}).click()
  49  |     await expect(admin).toHaveURL(/\/invoices\//)
  50  |     await expect(page.getByText('Agreement frozen', {exact:false})).toBeVisible()
  51  |   } finally { await admin.close() }
  52  | })
  53  | 
  54  | for (const locale of ['fa','en','ar','tr']) {
  55  |   test('smart entry routes personal, business and export in '+locale, async ({page}) => {
  56  |     const prefix = locale === 'fa' ? '' : '/'+locale
  57  |     await page.goto(prefix+'/shop')
  58  |     await expect(page.locator('html')).toHaveAttribute('dir',['fa','ar'].includes(locale)?'rtl':'ltr')
  59  |     const choices = page.locator('button[aria-pressed]')
  60  |     await expect(choices).toHaveCount(3)
  61  |     await choices.nth(0).click()
> 62  |     await expect(page.getByTestId('entry-country').locator('option[value=TR]')).toHaveCount(1)
      |                                                                                 ^ Error: expect(locator).toHaveCount(expected) failed
  63  |     await page.getByTestId('entry-country').selectOption('TR')
  64  |     await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/channel=retail/)
  65  |     await choices.nth(1).click()
  66  |     await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/wholesale\/request/)
  67  |     await choices.nth(2).click()
  68  |     await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/export\/request/)
  69  |     expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
  70  |   })
  71  | }
  72  | 
  73  | test.describe('self-hosted voice', () => {
  74  |   test('two browsers exchange real audio RTP through the QA SFU', async ({page,browser,baseURL}) => {
  75  |     test.setTimeout(120000)
  76  |     const context = await browser.newContext({baseURL,permissions:['microphone']})
  77  |     const admin = await context.newPage()
  78  |     const spy = () => {
  79  |       const original = window.RTCPeerConnection
  80  |       ;(window as any).__qaPeers = []
  81  |       window.RTCPeerConnection = new Proxy(original,{construct(target,args){const peer = new target(...args); (window as any).__qaPeers.push(peer); return peer}})
  82  |     }
  83  |     await page.context().addInitScript(spy); await context.addInitScript(spy)
  84  |     try {
  85  |       await signInCustomer(page)
  86  |       const token = await page.evaluate(() => localStorage.getItem('damghan-access'))
  87  |       const result = await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({name:'Voice QA',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
  88  |       expect(result.ok).toBe(true)
  89  |       const row = await result.json()
  90  |       const path='/en/negotiations/wholesale/'+row.id
  91  |       await page.goto(path)
  92  |       await signInCustomer(admin,'admin@damghan.com','AdminPass123!'); await admin.goto(path)
  93  |       await page.getByRole('button',{name:'Join voice call',exact:true}).click()
  94  |       await admin.getByRole('button',{name:'Join voice call',exact:true}).click()
  95  |       await expect(page.getByText('Both parties connected',{exact:true})).toBeVisible({timeout:30000})
  96  |       await expect(admin.getByText('Both parties connected',{exact:true})).toBeVisible({timeout:30000})
  97  |       for (const target of [page,admin]) {
  98  |         await expect.poll(() => target.evaluate(async () => {
  99  |           let bytes=0
  100 |           for (const peer of (window as any).__qaPeers || []) for (const stat of (await peer.getStats()).values()) if (stat.type==='inbound-rtp' && stat.kind==='audio') bytes+=stat.bytesReceived || 0
  101 |           return bytes
  102 |         }),{timeout:30000}).toBeGreaterThan(0)
  103 |       }
  104 |       await page.getByRole('button',{name:'Mute microphone',exact:true}).click()
  105 |       await expect(page.getByRole('button',{name:'Unmute microphone',exact:true})).toHaveAttribute('aria-pressed','true')
  106 |       await page.getByRole('button',{name:'Leave call',exact:true}).click()
  107 |       await expect(page.getByRole('button',{name:'Join voice call',exact:true})).toBeVisible()
  108 |     } finally { await context.close() }
  109 |   })
  110 | })
  111 | 
```