import {test,expect} from '@playwright/test'
import {signInCustomer} from './helpers/auth'

test.skip(process.env.SALES_SANDBOX!=='1','Requires isolated QA data')
const api=process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:18021'

test('real local assistant: bilateral consent, draft, human correction and original comparison',async({page,browser,baseURL})=>{
  test.setTimeout(240000)
  const admin=await browser.newPage({baseURL})
  try {
    await signInCustomer(page)
    const token=await page.evaluate(()=>localStorage.getItem('damghan-access'))
    const created=await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({name:'Assistant QA',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
    expect(created.ok).toBe(true)
    const row=await created.json(); const path='/en/negotiations/wholesale/'+row.id
    await page.goto(path)
    await signInCustomer(admin,'admin@damghan.com','AdminPass123!'); await admin.goto(path)
    const buyerPanel=page.getByTestId('neg-assistant'); const sellerPanel=admin.getByTestId('neg-assistant')
    await expect(buyerPanel.getByText('Waiting for consent from both parties',{exact:true})).toBeVisible()
    for(const [target,panel] of [[page,buyerPanel],[admin,sellerPanel]] as const) {
      if(target===admin) await expect(sellerPanel.getByTestId('ai-consent-status')).toHaveAttribute('data-buyer-consented','true')
      await panel.locator('summary').click(); await panel.getByTestId('ai-consent').check()
      const saved=target.waitForResponse(r=>r.url().endsWith('/consent') && r.request().method()==='POST')
      await panel.getByRole('button',{name:'Save consent',exact:true}).click(); expect((await saved).status()).toBe(200)
    }
    await expect(buyerPanel.getByTestId('ai-consent-status')).toHaveAttribute('data-seller-consented','true')
    await buyerPanel.getByRole('textbox',{name:'Text to process',exact:true}).fill('Buyer proposes delivery next month. No agreement has been accepted.')
    const queued=page.waitForResponse(r=>r.url().endsWith('/jobs') && r.request().method()==='POST')
    await buyerPanel.getByRole('button',{name:'Process locally',exact:true}).click(); expect((await queued).status()).toBe(200)
    const artifact=buyerPanel.getByTestId('ai-artifact').first()
    await expect(artifact).toBeVisible({timeout:180000})
    await expect(artifact).toContainText('Review the result carefully')
    await artifact.getByRole('button',{name:'Create an edited version',exact:true}).click()
    await page.getByTestId('admin-dialog').getByRole('textbox').fill('Human correction: delivery remains unagreed. Review by both parties is required.')
    const savedEdit=page.waitForResponse(r=>r.url().endsWith('/artifacts') && r.request().method()==='POST')
    await page.getByTestId('admin-dialog').getByRole('button',{name:'Submit',exact:true}).click()
    expect((await savedEdit).status()).toBe(200)
    await expect(page.getByTestId('admin-dialog')).toHaveCount(0)
    await expect(sellerPanel.getByTestId('ai-artifact').first()).toContainText('Human correction: delivery remains unagreed')
    await sellerPanel.getByTestId('ai-artifact').first().getByRole('button',{name:'Earlier versions',exact:true}).click()
    await expect(admin.getByTestId('admin-dialog')).toContainText('Version 1')
    await expect(admin.getByTestId('admin-dialog')).toContainText('Version 2')
    await expect(page.getByRole('button',{name:'Approve this exact version',exact:true})).toHaveCount(0)
  } finally {await admin.close()}
})
