import {test,expect} from '@playwright/test'
import {resolve} from 'node:path'
import {readFile} from 'node:fs/promises'
import {signInCustomer} from './helpers/auth'
const api=process.env.NUXT_PUBLIC_API_BASE||'http://localhost:18021'
test.skip(process.env.SALES_SANDBOX!=='1','Only synthetic QA microphone input')
test.use({permissions:['microphone'],launchOptions:{args:['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-audio-capture='+resolve('../docs/qa/voice21-synthetic.wav'),...(process.env.PLAYWRIGHT_LOCAL_CERT_PIN?['--ignore-certificate-errors-spki-list='+process.env.PLAYWRIGHT_LOCAL_CERT_PIN]:[])]}})
test('consented browser voice note is transcribed locally, playable and downloadable without an agreement',async({page,browser,baseURL})=>{
  test.setTimeout(180000)
  const context=await browser.newContext({baseURL}),admin=await context.newPage()
  try{
    await signInCustomer(page)
    const token=await page.evaluate(()=>localStorage.getItem('damghan-access'))
    const headers={'Content-Type':'application/json',Authorization:'Bearer '+token}
    const created=await fetch(api+'/api/v1/wholesale/requests',{method:'POST',headers,body:JSON.stringify({name:'Voice note QA',email:'customer@damghan.com',phone:'1',country:'IR',city:'QA',packaging_code:'bulk',weight_g:5000})})
    expect(created.ok).toBe(true);const item=await created.json(),path='/en/negotiations/wholesale/'+item.id
    await page.goto(path);await signInCustomer(admin,'admin@damghan.com','AdminPass123!');await admin.goto(path)
    for(const target of [page,admin]){
      const panel=target.getByTestId('neg-assistant')
      if(target===admin)await expect(panel.getByTestId('ai-consent-status')).toHaveAttribute('data-buyer-consented','true')
      await panel.locator('details').first().locator('summary').click()
      await panel.getByTestId('ai-consent').check();await panel.getByTestId('ai-recording-consent').check()
      const saving=target.waitForResponse(response=>response.url().endsWith('/consent')&&response.request().method()==='POST')
      await panel.getByRole('button',{name:'Save consent',exact:true}).click();expect((await saving).status()).toBe(200)
    }
    const panel=page.getByTestId('neg-assistant')
    await panel.getByRole('button',{name:'Record a voice note',exact:true}).click()
    await expect(panel.getByText('Recording your microphone',{exact:false})).toBeVisible()
    await page.waitForTimeout(13000)
    await panel.getByRole('button',{name:'Stop recording',exact:true}).click()
    const sending=page.waitForResponse(response=>response.url().endsWith('/audio')&&response.request().method()==='POST')
    await panel.getByRole('button',{name:'Send for transcription',exact:true}).click();expect((await sending).status()).toBe(200)
    await expect(panel.getByRole('button',{name:'Listen to voice note',exact:true})).toBeVisible({timeout:120000})
    await panel.getByRole('button',{name:'Listen to voice note',exact:true}).click()
    await panel.locator('audio').evaluate((audio:HTMLAudioElement)=>audio.play())
    await expect.poll(()=>panel.locator('audio').evaluate((audio:HTMLAudioElement)=>audio.currentTime>0&&!audio.paused)).toBe(true)
    const first=page.waitForEvent('download');await panel.getByRole('button',{name:'Download original voice note',exact:true}).click()
    const original=await readFile((await (await first).path())!)
    expect(original.subarray(0,4).toString('hex')).toBe('1a45dfa3')
    const second=page.waitForEvent('download');await panel.getByRole('button',{name:'Download original voice note',exact:true}).click()
    expect(original.equals(await readFile((await (await second).path())!))).toBe(true)
    await panel.getByText('Download this version',{exact:true}).click()
    const text=page.waitForEvent('download');await panel.getByRole('button',{name:/Download this version/}).first().click()
    const artifact=JSON.parse(await readFile((await (await text).path())!,'utf8'))
    expect(artifact.kind).toBe('transcript');expect(artifact.language).toBe('en')
    expect(artifact.content.toLowerCase()).toContain('draft')
    await expect(page.getByRole('button',{name:'Approve this exact version',exact:true})).toHaveCount(0)
  }finally{await context.close()}
})
