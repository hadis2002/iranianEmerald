import {test,expect} from '@playwright/test'
import {signInCustomer} from './helpers/auth'
const api=process.env.NUXT_PUBLIC_API_BASE||'http://localhost:18021'
test.skip(process.env.SALES_SANDBOX!=='1','Private synthetic QA records only')
test('room data request opens a private support case and preserves conversation',async({page})=>{
  await signInCustomer(page)
  const token=await page.evaluate(()=>localStorage.getItem('damghan-access'))
  const headers={'Content-Type':'application/json',Authorization:'Bearer '+token}
  const created=await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers,body:JSON.stringify({name:'Privacy QA',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000})})
  expect(created.ok).toBe(true)
  const item=await created.json()
  await page.goto('/en/negotiations/wholesale/'+item.id)
  await page.getByTestId('neg-message').fill('QA original conversation must remain unchanged.')
  await page.getByRole('button',{name:'Send message',exact:true}).click()
  await expect(page.getByRole('log')).toContainText('QA original conversation')
  const data=page.getByTestId('room-data')
  await data.locator('summary').click()
  await data.getByRole('textbox').fill('Please provide a copy of this private QA conversation.')
  const submitting=page.waitForResponse(response=>response.url().endsWith('/data-requests')&&response.request().method()==='POST')
  await data.getByRole('button',{name:'Submit for review',exact:true}).click()
  const response=await submitting;expect(response.status()).toBe(200)
  await expect(page.getByRole('log')).toContainText('QA original conversation must remain unchanged.')
  await data.getByRole('link',{name:/Open my data request/}).click()
  await expect(page).toHaveURL(/\/tickets\//)
  await expect(page.locator('main')).toContainText('Please provide a copy of this private QA conversation.')
})
