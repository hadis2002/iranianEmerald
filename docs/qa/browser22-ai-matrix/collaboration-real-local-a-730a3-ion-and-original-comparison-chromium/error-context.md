# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: collaboration.spec.ts >> real local assistant: bilateral consent, draft, human correction and original comparison
- Location: tests\e2e\collaboration.spec.ts:7:1

# Error details

```
Error: expect(locator).toContainText(expected) failed

Locator: getByTestId('neg-assistant').getByTestId('ai-artifact').first()
Expected substring: "Human correction: delivery remains unagreed"
Received string:    "Summary · Version 1By Leila Karimi · Local model · Dec 22, 2026, 9:36 AMReview the result carefully; language detection or transcription may be uncertain.Buyer proposes delivery next month. No agreement has been accepted.Create an edited versionEarlier versions"
Timeout: 5000ms

Call log:
  - Expect "toContainText" with timeout 5000ms
  - waiting for getByTestId('neg-assistant').getByTestId('ai-artifact').first()
    7 × locator resolved to <article data-testid="ai-artifact" class="border-t border-[var(--line)] pt-4 space-y-3">…</article>
      - unexpected value "Summary · Version 1By Leila Karimi · Local model · Dec 22, 2026, 9:36 AMReview the result carefully; language detection or transcription may be uncertain.Buyer proposes delivery next month. No agreement has been accepted.Create an edited versionEarlier versions"

```

```yaml
- article:
  - strong: Summary · Version 1
  - paragraph:
    - text: By Leila Karimi · Local model ·
    - time: Dec 22, 2026, 9:36 AM
  - paragraph: Review the result carefully; language detection or transcription may be uncertain.
  - paragraph: Buyer proposes delivery next month. No agreement has been accepted.
  - button "Create an edited version"
  - button "Earlier versions"
```

# Test source

```ts
  1  | import {test,expect} from '@playwright/test'
  2  | import {signInCustomer} from './helpers/auth'
  3  | 
  4  | test.skip(process.env.SALES_SANDBOX!=='1','Requires isolated QA data')
  5  | const api=process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:18021'
  6  | 
  7  | test('real local assistant: bilateral consent, draft, human correction and original comparison',async({page,browser,baseURL})=>{
  8  |   test.setTimeout(240000)
  9  |   const admin=await browser.newPage({baseURL})
  10 |   try {
  11 |     await signInCustomer(page)
  12 |     const token=await page.evaluate(()=>localStorage.getItem('damghan-access'))
  13 |     const created=await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({name:'Assistant QA',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
  14 |     expect(created.ok).toBe(true)
  15 |     const row=await created.json(); const path='/en/negotiations/wholesale/'+row.id
  16 |     await page.goto(path)
  17 |     await signInCustomer(admin,'admin@damghan.com','AdminPass123!'); await admin.goto(path)
  18 |     const buyerPanel=page.getByTestId('neg-assistant'); const sellerPanel=admin.getByTestId('neg-assistant')
  19 |     await expect(buyerPanel.getByText('Waiting for consent from both parties',{exact:true})).toBeVisible()
  20 |     for(const [target,panel] of [[page,buyerPanel],[admin,sellerPanel]] as const) {
  21 |       if(target===admin) await expect(sellerPanel.getByTestId('ai-consent-status')).toHaveAttribute('data-buyer-consented','true')
  22 |       await panel.locator('summary').click(); await panel.getByTestId('ai-consent').check()
  23 |       const saved=target.waitForResponse(r=>r.url().endsWith('/consent') && r.request().method()==='POST')
  24 |       await panel.getByRole('button',{name:'Save consent',exact:true}).click(); expect((await saved).status()).toBe(200)
  25 |     }
  26 |     await expect(buyerPanel.getByTestId('ai-consent-status')).toHaveAttribute('data-seller-consented','true')
  27 |     await buyerPanel.getByRole('textbox',{name:'Text to process',exact:true}).fill('Buyer proposes delivery next month. No agreement has been accepted.')
  28 |     const queued=page.waitForResponse(r=>r.url().endsWith('/jobs') && r.request().method()==='POST')
  29 |     await buyerPanel.getByRole('button',{name:'Process locally',exact:true}).click(); expect((await queued).status()).toBe(200)
  30 |     const artifact=buyerPanel.getByTestId('ai-artifact').first()
  31 |     await expect(artifact).toBeVisible({timeout:180000})
  32 |     await expect(artifact).toContainText('Review the result carefully')
  33 |     await artifact.getByRole('button',{name:'Create an edited version',exact:true}).click()
  34 |     await page.getByTestId('admin-dialog').getByRole('textbox').fill('Human correction: delivery remains unagreed. Review by both parties is required.')
  35 |     await page.getByTestId('admin-dialog').getByRole('button',{name:'Submit',exact:true}).click()
> 36 |     await expect(sellerPanel.getByTestId('ai-artifact').first()).toContainText('Human correction: delivery remains unagreed')
     |                                                                  ^ Error: expect(locator).toContainText(expected) failed
  37 |     await sellerPanel.getByTestId('ai-artifact').first().getByRole('button',{name:'Earlier versions',exact:true}).click()
  38 |     await expect(admin.getByTestId('admin-dialog')).toContainText('Version 1')
  39 |     await expect(admin.getByTestId('admin-dialog')).toContainText('Version 2')
  40 |     await expect(page.getByRole('button',{name:'Approve this exact version',exact:true})).toHaveCount(0)
  41 |   } finally {await admin.close()}
  42 | })
  43 | 
```