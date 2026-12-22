# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: room-data.spec.ts >> room data request opens a private support case and preserves conversation
- Location: tests\e2e\room-data.spec.ts:5:1

# Error details

```
Error: expect(locator).toContainText(expected) failed

Locator: locator('main')
Expected substring: "Please provide a copy of this private QA conversation."
Error: strict mode violation: locator('main') resolved to 2 elements:
    1) <main id="main" data-v-344ab675="" class="min-w-0 flex-1">…</main> aka locator('#main')
    2) <main class="container-page py-10 lg:py-16 page-leave-active page-leave-to">…</main> aka locator('#main').getByRole('main')

Call log:
  - Expect "toContainText" with timeout 5000ms
  - waiting for locator('main')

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
    - main [ref=f2e37]:
      - generic [ref=f2e38]:
        - paragraph [ref=f2e39]: Negin Sabz Iran · WS-261222-506500
        - heading "Your private trade room" [level=1] [ref=f2e40]
        - paragraph [ref=f2e41]: Shape the details together. Every proposal keeps its own history.
      - generic [ref=f2e42]:
        - status [ref=f2e43]: ● Live updates connected
        - link "My orders" [ref=f2e44] [cursor=pointer]:
          - /url: /en/orders
      - generic [ref=f2e45]:
        - region [ref=f2e46]:
          - generic [ref=f2e47]:
            - generic [ref=f2e48]:
              - heading "Private voice call" [level=2] [ref=f2e49]
              - paragraph [ref=f2e50]: Audio is not recorded. Joining requests microphone access; you can leave at any time.
            - status [ref=f2e51]: Not connected
          - generic [ref=f2e52]:
            - text: Microphone
            - combobox "Microphone" [ref=f2e53]:
              - option "Browser default microphone" [selected]
          - button "Join voice call" [ref=f2e55] [cursor=pointer]
          - group [ref=f2e56]:
            - generic "Microphone and connection help" [ref=f2e57] [cursor=pointer]
        - paragraph [ref=f2e58]:
          - generic [ref=f2e59]: ● Buyer · Online recently
          - generic [ref=f2e60]: ○ Seller · Not currently connected
        - region [ref=f2e61]:
          - heading "Conversation" [level=2] [ref=f2e63]
          - log [ref=f2e64]:
            - article [ref=f2e65]:
              - generic [ref=f2e66]:
                - strong [ref=f2e67]: Buyer
                - time [ref=f2e68]: Dec 22, 2026 · 15:11
              - paragraph [ref=f2e69]: QA original conversation must remain unchanged.
          - generic [ref=f2e70]:
            - generic [ref=f2e71]:
              - text: Write a message
              - textbox "Write a message" [ref=f2e72]
            - generic [ref=f2e73]:
              - generic [ref=f2e74]:
                - text: Original language
                - combobox "Original language" [ref=f2e75]:
                  - option "Automatic / original" [selected]
                  - option "FA"
                  - option "EN"
                  - option "AR"
                  - option "TR"
              - button "Send message" [disabled] [ref=f2e76]
            - group [ref=f2e77]:
              - generic "Attach PDF or image · Suggest a meeting" [ref=f2e78] [cursor=pointer]
        - region [ref=f2e79]:
          - generic [ref=f2e80]:
            - heading "Formal proposals" [level=2] [ref=f2e81]
            - button "New proposal" [ref=f2e82] [cursor=pointer]
          - paragraph [ref=f2e83]: Start with a proposal. A message alone never creates an agreement.
      - region [ref=f2e84]:
        - generic [ref=f2e85]:
          - heading "Local language assistant" [level=2] [ref=f2e86]
          - paragraph [ref=f2e87]: AI output is a draft. It never approves an agreement or replaces review by both parties.
        - group [ref=f2e88]:
          - generic "I consent to processing the selected text and audio on the store’s own servers." [ref=f2e89] [cursor=pointer]
        - paragraph [ref=f2e90]:
          - text: Buyer ☐ · Seller ☐
          - generic [ref=f2e91]: Waiting for consent from both parties
        - status
      - generic [ref=f2e92]:
        - heading "Your private room data" [level=2] [ref=f2e93]
        - paragraph [ref=f2e94]: Live calls are not recorded. Voice notes are recorded only when you start the recorder and both parties consent. Selected text and audio are processed on the store’s servers. Original files, transcripts and edit versions remain in the private record; withdrawing consent stops new processing, without approving or changing a commercial agreement.
        - paragraph [ref=f2e95]: The business operator must specify the applicable retention period. You can request a copy, correction or deletion review. Required contractual, payment or legal evidence may need to be retained; a request does not automatically erase records.
        - group [ref=f2e96]:
          - generic "Request a data review" [ref=f2e97] [cursor=pointer]
          - generic [ref=f2e98]:
            - generic [ref=f2e99]:
              - text: Request type
              - combobox "Request type" [ref=f2e100]:
                - option "Copy of my room data" [selected]
                - option "Review a correction"
                - option "Review deletion of my data"
            - generic [ref=f2e101]:
              - text: Describe the data and your request
              - textbox "Describe the data and your request" [ref=f2e102]: Please provide a copy of this private QA conversation.
            - paragraph [ref=f2e103]: A private support case will be opened. The team will review identity, retention duties and the requested scope, then reply in that case.
            - link "Open my data request · TK-261222-761627" [active] [ref=f2e104] [cursor=pointer]:
              - /url: /en/tickets/f390b03a-037d-49ba-8724-766d2a21ace6
      - paragraph [ref=f2e106]: Only you and authorised store staff can access this room. Messages and proposals are retained with the trade record. Contact support for privacy and retention requests.
  - contentinfo [ref=f2e107]:
    - generic [ref=f2e109]:
      - generic [ref=f2e110]:
        - link "Negin Sabz Iran" [ref=f2e111] [cursor=pointer]:
          - /url: /en
        - paragraph [ref=f2e113]: A Taste of Authentic Iran
        - paragraph [ref=f2e114]: Damghan baklava with pistachio and almond — for the table, gifting, and the world.
      - navigation "Explore" [ref=f2e115]:
        - paragraph [ref=f2e116]: Explore
        - list [ref=f2e117]:
          - listitem [ref=f2e118]:
            - link "Home" [ref=f2e119] [cursor=pointer]:
              - /url: /en
          - listitem [ref=f2e120]:
            - link "Sales terms and customer rights" [ref=f2e121] [cursor=pointer]:
              - /url: /en/terms
          - listitem [ref=f2e122]:
            - link "About" [ref=f2e123] [cursor=pointer]:
              - /url: /en/about
          - listitem [ref=f2e124]:
            - link "Journal" [ref=f2e125] [cursor=pointer]:
              - /url: /en/articles
          - listitem [ref=f2e126]:
            - link "Contact" [ref=f2e127] [cursor=pointer]:
              - /url: /en/contact
          - listitem [ref=f2e128]:
            - link "Support" [ref=f2e129] [cursor=pointer]:
              - /url: /en/support
      - navigation "Shop" [ref=f2e130]:
        - paragraph [ref=f2e131]: Shop
        - list [ref=f2e132]:
          - listitem [ref=f2e133]:
            - link "Baklava" [ref=f2e134] [cursor=pointer]:
              - /url: /en/product
          - listitem [ref=f2e135]:
            - link "Cart" [ref=f2e136] [cursor=pointer]:
              - /url: /en/cart
          - listitem [ref=f2e137]:
            - link "Track order" [ref=f2e138] [cursor=pointer]:
              - /url: /en/track-order
      - navigation "Services" [ref=f2e139]:
        - paragraph [ref=f2e140]: Services
        - list [ref=f2e141]:
          - listitem [ref=f2e142]:
            - link "Wholesale" [ref=f2e143] [cursor=pointer]:
              - /url: /en/wholesale
          - listitem [ref=f2e144]:
            - link "Export" [ref=f2e145] [cursor=pointer]:
              - /url: /en/export
      - navigation "Your account" [ref=f2e146]:
        - paragraph [ref=f2e147]: Your account
        - list [ref=f2e148]:
          - listitem [ref=f2e149]:
            - link "My orders" [ref=f2e150] [cursor=pointer]:
              - /url: /en/orders
          - listitem [ref=f2e151]:
            - link "Account" [ref=f2e152] [cursor=pointer]:
              - /url: /en/account
          - listitem [ref=f2e153]:
            - link "Tickets" [ref=f2e154] [cursor=pointer]:
              - /url: /en/tickets
    - generic [ref=f2e156]:
      - paragraph [ref=f2e157]:
        - generic [ref=f2e158]: © 2026
        - generic [ref=f2e159]: Negin Sabz Iran. All rights reserved.
      - link "IP Geolocation by DB-IP" [ref=f2e160] [cursor=pointer]:
        - /url: https://db-ip.com
  - button "Quick access" [ref=f2e162] [cursor=pointer]
```

# Test source

```ts
  1  | import {test,expect} from '@playwright/test'
  2  | import {signInCustomer} from './helpers/auth'
  3  | const api=process.env.NUXT_PUBLIC_API_BASE||'http://localhost:18021'
  4  | test.skip(process.env.SALES_SANDBOX!=='1','Private synthetic QA records only')
  5  | test('room data request opens a private support case and preserves conversation',async({page})=>{
  6  |   await signInCustomer(page)
  7  |   const token=await page.evaluate(()=>localStorage.getItem('damghan-access'))
  8  |   const headers={'Content-Type':'application/json',Authorization:'Bearer '+token}
  9  |   const created=await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers,body:JSON.stringify({name:'Privacy QA',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000})})
  10 |   expect(created.ok).toBe(true)
  11 |   const item=await created.json()
  12 |   await page.goto('/en/negotiations/wholesale/'+item.id)
  13 |   await page.getByTestId('neg-message').fill('QA original conversation must remain unchanged.')
  14 |   await page.getByRole('button',{name:'Send message',exact:true}).click()
  15 |   await expect(page.getByRole('log')).toContainText('QA original conversation')
  16 |   const data=page.getByTestId('room-data')
  17 |   await data.locator('summary').click()
  18 |   await data.getByRole('textbox').fill('Please provide a copy of this private QA conversation.')
  19 |   const submitting=page.waitForResponse(response=>response.url().endsWith('/data-requests')&&response.request().method()==='POST')
  20 |   await data.getByRole('button',{name:'Submit for review',exact:true}).click()
  21 |   const response=await submitting;expect(response.status()).toBe(200)
  22 |   await expect(page.getByRole('log')).toContainText('QA original conversation must remain unchanged.')
  23 |   await data.getByRole('link',{name:/Open my data request/}).click()
  24 |   await expect(page).toHaveURL(/\/tickets\//)
> 25 |   await expect(page.locator('main')).toContainText('Please provide a copy of this private QA conversation.')
     |                                      ^ Error: expect(locator).toContainText(expected) failed
  26 | })
  27 | 
```