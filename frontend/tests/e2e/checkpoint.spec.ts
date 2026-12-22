import {test,expect} from '@playwright/test'
import {signInCustomer} from './helpers/auth'
const api=process.env.NUXT_PUBLIC_API_BASE||'http://localhost:18021'
test.skip(process.env.SALES_SANDBOX!=='1','Requires isolated QA database')

test('saved address and profile prefill, request draft survives reload and review/back',async({page})=>{
  await signInCustomer(page)
  const token=await page.evaluate(()=>localStorage.getItem('damghan-access'))
  const headers={'Content-Type':'application/json',Authorization:'Bearer '+token}
  const old=await(await fetch(api+'/api/v1/account/addresses',{headers})).json()
  const response=await fetch(api+'/api/v1/account/addresses',{method:'POST',headers,body:JSON.stringify({label:'Synthetic QA draft address',full_name:'QA Recipient',phone:'1234567890',country:'TR',province:'Istanbul',city:'Istanbul',line1:'Synthetic QA address, not a delivery destination',is_default:true})})
  expect(response.ok).toBe(true)
  const address=await response.json()
  try{
    await page.goto('/en/wholesale/request?country=TR')
    await expect(page.getByLabel('Email',{exact:true})).toHaveValue('customer@damghan.com')
    const details=page.locator('fieldset[data-step="0"]')
    const name=details.locator('input').first()
    await name.fill('Synthetic QA Buyer')
    await details.getByLabel('Phone',{exact:true}).fill('1234567890')
    await page.getByTestId('request-next').click()
    await expect(page.locator('fieldset[data-step="1"] input').last()).toHaveValue('Synthetic QA address, not a delivery destination')
    await page.getByTestId('request-next').click()
    await page.locator('fieldset[data-step="2"] textarea').fill('Synthetic QA draft: seller should recommend packaging.')
    await page.getByTestId('request-next').click()
    await expect(page.getByRole('heading',{name:'Review your request'})).toBeVisible()
    await expect(page.getByText('Draft saved for this browser session')).toBeVisible()
    await page.reload()
    await expect(page.getByRole('heading',{name:'Review your request'})).toBeVisible()
    await expect(page.getByText('Synthetic QA draft: seller should recommend packaging.',{exact:true})).toBeVisible()
    await page.getByRole('button',{name:'Back',exact:true}).click()
    await expect(page.locator('fieldset[data-step="2"] textarea')).toHaveValue('Synthetic QA draft: seller should recommend packaging.')
  }finally{
    expect((await fetch(api+'/api/v1/account/addresses/'+address.id,{method:'DELETE',headers})).ok).toBe(true)
    const prior=old.find((row:any)=>row.is_default)
    if(prior)await fetch(api+'/api/v1/account/addresses/'+prior.id+'/default',{method:'POST',headers})
  }
})

test('meeting language, presence and text reconnect recover missed private messages',async({page,browser,baseURL})=>{
  test.setTimeout(120000)
  await page.addInitScript(()=>{const Original=window.WebSocket;(window as any).__qaTextSockets=[];window.WebSocket=new Proxy(Original,{construct(target,args){const socket=new target(...args);if(String(args[0]).includes('/ws/negotiations/'))(window as any).__qaTextSockets.push(socket);return socket}})})
  const admin=await browser.newPage({baseURL})
  try{
    await signInCustomer(page)
    const token=await page.evaluate(()=>localStorage.getItem('damghan-access'))
    const headers={'Content-Type':'application/json',Authorization:'Bearer '+token}
    const response=await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers,body:JSON.stringify({name:'QA reconnect',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
    expect(response.ok).toBe(true);const row=await response.json(),path='/en/negotiations/wholesale/'+row.id
    await page.goto(path);await signInCustomer(admin,'admin@damghan.com','AdminPass123!');await admin.goto(path)
    await expect(page.getByText('Seller · Online',{exact:false})).toBeVisible({timeout:20000})
    await page.getByLabel('Original language',{exact:false}).selectOption('tr')
    await page.getByTestId('neg-message').fill('Synthetic QA meeting; commercial terms remain unagreed.')
    await page.locator('details').filter({has:page.locator('input[type="datetime-local"]')}).locator('summary').click()
    await page.locator('input[type="datetime-local"]').fill('2027-01-15T14:30')
    const sent=page.waitForResponse(r=>r.url().endsWith('/messages')&&r.request().method()==='POST')
    await page.getByRole('button',{name:'Send message',exact:true}).click()
    const message=await(await sent).json();expect(message.language).toBe('tr');expect(message.meeting_at).toBeTruthy()
    await expect(admin.getByRole('log')).toContainText('Synthetic QA meeting')
    await page.context().setOffline(true)
    await page.evaluate(()=>{for(const socket of (window as any).__qaTextSockets)socket.close()})
    await admin.getByTestId('neg-message').fill('Synthetic QA message sent while buyer was offline.')
    await admin.getByRole('button',{name:'Send message',exact:true}).click()
    await expect(admin.getByRole('log')).toContainText('while buyer was offline')
    await page.context().setOffline(false)
    await expect(page.getByRole('log')).toContainText('while buyer was offline',{timeout:30000})
    await expect(page.getByText('Live updates connected',{exact:false})).toBeVisible({timeout:30000})
  }finally{await page.context().setOffline(false);await admin.close()}
})
