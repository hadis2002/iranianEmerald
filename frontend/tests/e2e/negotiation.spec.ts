import { test, expect } from '@playwright/test'
import { signInCustomer } from './helpers/auth'
test.use({permissions:['microphone'],launchOptions:{args:['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream',...(process.env.PLAYWRIGHT_LOCAL_CERT_PIN?['--ignore-certificate-errors-spki-list='+process.env.PLAYWRIGHT_LOCAL_CERT_PIN]:[])]}})

test.skip(process.env.SALES_SANDBOX !== '1', 'Requires isolated QA database')
const api = process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:18021'

test('private two-party room: live text, counterproposal, approvals and proforma', async ({page,browser,baseURL}) => {
  test.setTimeout(120000)
  const admin = await browser.newPage({baseURL})
  try {
    await signInCustomer(page)
    const token = await page.evaluate(() => localStorage.getItem('damghan-access'))
    const created = await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({name:'QA Buyer',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
    expect(created.ok).toBe(true)
    const request = await created.json()
    const path = '/en/negotiations/wholesale/'+request.id
    await page.goto(path)
    await signInCustomer(admin,'admin@damghan.com','AdminPass123!')
    await admin.goto(path)
    await expect(page.getByRole('heading',{name:'Your private trade room'})).toBeVisible()
    await page.getByTestId('neg-message').fill('QA discussion: 5 kg, full payment. <b>literal text</b>')
    await page.getByRole('button',{name:'Send message',exact:true}).click()
    await expect(admin.getByRole('log')).toContainText('5 kg, full payment')
    await expect(admin.getByRole('log').locator('b')).toHaveCount(0)
    await page.getByRole('button',{name:'New proposal',exact:true}).click()
    const dialog = page.getByTestId('admin-dialog')
    await dialog.locator('[name=unit_price]').fill('1200000')
    await dialog.locator('[name=shipping]').fill('100000')
    await dialog.getByRole('button',{name:'Submit',exact:true}).click()
    await expect(dialog).toHaveCount(0)
    await expect(admin.getByRole('button',{name:'Use as counterproposal'})).toBeVisible()
    await admin.getByRole('button',{name:'Use as counterproposal'}).click()
    await admin.getByTestId('admin-dialog').locator('[name=shipping]').fill('150000')
    await admin.getByTestId('admin-dialog').locator('[name=quantity]').fill('2')
    await admin.getByTestId('admin-dialog').getByRole('button',{name:'Submit',exact:true}).click()
    await expect(page.getByText('Replaced by a newer version')).toBeVisible()
    const versionTwo=page.locator('article').filter({has:page.getByText('Version 2 · Seller',{exact:true})})
    await versionTwo.locator('summary').click()
    await expect(versionTwo.locator('del').filter({hasText:'100000'})).toBeVisible()
    await expect(versionTwo).toContainText('150000')
    const approval = page.waitForResponse(r => r.url().endsWith('/decisions') && r.request().method()==='POST')
    await page.getByRole('button',{name:'Approve this exact version'}).click()
    expect((await approval).status()).toBe(200)
    const currentAdmin = admin.locator('article').filter({has:admin.getByText('Version 2 · Seller',{exact:true})})
    await expect(currentAdmin).toHaveCount(1)
    await expect(currentAdmin.getByText(/Buyer approval/)).not.toContainText('Awaiting approval')
    const sellerApproval = admin.waitForResponse(r => r.url().endsWith('/decisions') && r.request().method()==='POST')
    await admin.getByRole('button',{name:'Approve this exact version'}).click()
    expect((await sellerApproval).status()).toBe(200)
    await expect(page.getByText('Agreed by both parties')).toBeVisible()
    await admin.getByRole('checkbox').check()
    await admin.getByRole('button',{name:'Issue agreed proforma'}).click()
    await expect(admin).toHaveURL(/\/invoices\//)
    await expect(page.getByText('Agreement frozen', {exact:false})).toBeVisible()
  } finally { await admin.close() }
})

for (const locale of ['fa','en','ar','tr']) {
  test('smart entry routes personal, business and export in '+locale, async ({page}) => {
    const prefix = locale === 'fa' ? '' : '/'+locale
    await page.goto(prefix+'/shop')
    await expect(page.locator('html')).toHaveAttribute('dir',['fa','ar'].includes(locale)?'rtl':'ltr')
    const choices = page.locator('button[aria-pressed]')
    await expect(choices).toHaveCount(3)
    await choices.nth(0).click()
    await expect(page.getByTestId('entry-country').locator('option[value=TR]')).toHaveCount(1)
    await page.getByTestId('entry-country').selectOption('TR')
    await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/channel=retail/)
    await choices.nth(1).click()
    await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/wholesale\/request/)
    await choices.nth(2).click()
    await expect(page.locator('a.btn-primary').last()).toHaveAttribute('href',/export\/request/)
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
  })
}

test.describe('self-hosted voice', () => {
  test('two browsers exchange real audio RTP through the QA SFU', async ({page,browser,baseURL}) => {
    test.setTimeout(120000)
    const context = await browser.newContext({baseURL,permissions:['microphone']})
    const admin = await context.newPage()
    const spy = () => {
      const original = window.RTCPeerConnection
      ;(window as any).__qaPeers = []
      window.RTCPeerConnection = new Proxy(original,{construct(target,args){const peer = new target(...args); (window as any).__qaPeers.push(peer); return peer}})
    }
    await page.context().addInitScript(spy); await context.addInitScript(spy)
    try {
      await signInCustomer(page)
      const token = await page.evaluate(() => localStorage.getItem('damghan-access'))
      const result = await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers:{'Content-Type':'application/json',Authorization:'Bearer '+token},body:JSON.stringify({name:'Voice QA',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000,quantity:1})})
      expect(result.ok).toBe(true)
      const row = await result.json()
      const path='/en/negotiations/wholesale/'+row.id
      await page.goto(path)
      await signInCustomer(admin,'admin@damghan.com','AdminPass123!'); await admin.goto(path)
      await page.getByRole('button',{name:'Join voice call',exact:true}).click()
      await admin.getByRole('button',{name:'Join voice call',exact:true}).click()
      await expect(page.getByText('Both parties connected',{exact:true})).toBeVisible({timeout:30000})
      await expect(admin.getByText('Both parties connected',{exact:true})).toBeVisible({timeout:30000})
      for (const target of [page,admin]) {
        await expect.poll(() => target.evaluate(async () => {
          let bytes=0
          for (const peer of (window as any).__qaPeers || []) for (const stat of (await peer.getStats()).values()) if (stat.type==='inbound-rtp' && stat.kind==='audio') bytes+=stat.bytesReceived || 0
          return bytes
        }),{timeout:30000}).toBeGreaterThan(0)
      }
      await page.getByRole('button',{name:'Mute microphone',exact:true}).click()
      await expect(page.getByRole('button',{name:'Unmute microphone',exact:true})).toHaveAttribute('aria-pressed','true')
      await page.getByRole('button',{name:'Leave call',exact:true}).click()
      await expect(page.getByRole('button',{name:'Join voice call',exact:true})).toBeVisible()
    } finally { await context.close() }
  })
})
