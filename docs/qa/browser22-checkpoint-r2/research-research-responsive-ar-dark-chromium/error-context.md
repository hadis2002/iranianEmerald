# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: research.spec.ts >> research responsive ar dark
- Location: tests\e2e\research.spec.ts:36:78

# Error details

```
Error: expect(locator).toHaveClass(expected) failed

Locator: locator('html')
Expected pattern: /dark/
Received string:  "light"
Timeout: 5000ms

Call log:
  - Expect "toHaveClass" with timeout 5000ms
  - waiting for locator('html')
    14 × locator resolved to <html lang="ar" dir="rtl" class="light">…</html>
       - unexpected value "light"

```

```yaml
- document:
  - complementary
  - banner
  - main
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
  19 |   const row=panel.locator('article').filter({has:page.getByRole('heading',{name:title,exact:true})})
  20 |   await expect(row).toContainText('Awaiting review')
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
  33 |   await expect(page.locator('form').first().locator('input').first()).toHaveValue('')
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
> 44 |   await expect(page.locator('html')).toHaveClass(new RegExp(mode))
     |                                      ^ Error: expect(locator).toHaveClass(expected) failed
  45 |   await expect(page.locator('html')).toHaveAttribute('dir',['fa','ar'].includes(locale)?'rtl':'ltr')
  46 |   expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(2)
  47 |   expect(await panel.innerText()).not.toMatch(/research\.[a-zA-Z]+/)
  48 |   await panel.screenshot({path:info.outputPath(`research-${locale}-${mode}.png`)})
  49 | })
  50 | 
```