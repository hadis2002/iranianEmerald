import {test,expect} from '@playwright/test'

test.skip(process.env.SALES_SANDBOX!=='1','Requires the isolated QA SMTP capture service')
const inbox='http://localhost:18025'

test('real email OTP is captured locally, verified and creates a valid session',async({page})=>{
  await page.goto('/en/login')
  await page.getByRole('tab',{name:'Email',exact:true}).click()
  await page.locator('input[name=email]').fill('customer@damghan.com')
  const pending=page.waitForResponse(r=>r.url().endsWith('/auth/otp/request') && r.request().method()==='POST')
  await page.locator('form button[type=submit], form .auth-submit').click()
  const result=await pending
  expect(result.status()).toBe(200)
  const requested=await result.json()
  expect(requested.development_code).toBeUndefined()
  await expect(page.locator('.otp-grid input')).toHaveCount(6)
  let code=''
  await expect.poll(async()=>{
    const response=await fetch(inbox+'/api/v1/search?query='+encodeURIComponent('to:customer@damghan.com'))
    const items=await response.json()
    const message=items.messages?.[0]
    if(!message) return false
    const detail=await (await fetch(inbox+'/api/v1/message/'+message.ID)).json()
    code=String(detail.Text).match(/\b\d{6}\b/)?.[0] || ''
    return code.length===6
  },{timeout:15000}).toBe(true)
  for(let index=0;index<6;index++) await page.locator('.otp-grid input').nth(index).fill(code[index])
  await page.locator('.code-flow .auth-submit').click()
  await expect(page).not.toHaveURL(/\/login/)
  expect(await page.evaluate(()=>!!localStorage.getItem('damghan-access'))).toBe(true)
})

test('delivery failure has a specific Persian message instead of a server outage',async({page})=>{
  await page.goto('/login')
  await page.getByRole('tab',{name:'ایمیل',exact:true}).click()
  await page.route('**/api/v1/auth/otp/request',route=>route.fulfill({status:503,json:{code:'email_delivery_unavailable',message:'Verification delivery is currently unavailable'}}))
  await page.locator('input[name=email]').fill('qa-delivery@example.invalid')
  await page.locator('form .auth-submit').click()
  await expect(page.getByRole('alert')).toContainText('ارسال ایمیل کد ورود ممکن نشد')
  await expect(page.getByRole('alert')).not.toContainText('سرور در دسترس نیست')
})
