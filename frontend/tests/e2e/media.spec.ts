import {test,expect} from '@playwright/test'
import {resolve} from 'node:path'
const api=process.env.NUXT_PUBLIC_API_BASE||'http://localhost:18021'
for(const locale of ['fa','en','ar','tr'])test('reviewed video is gesture-loaded and labelled in '+locale,async({page},info)=>{
  const requests:string[]=[]
  page.on('request',request=>{if(request.url().endsWith('/qa-video.mp4'))requests.push(request.url())})
  await page.route('**/api/v1/sales/terms',async route=>{
    const response=await route.fetch(),data=await response.json()
    data.content.media=[{kind:'video',path:'/media/product/qa-video.mp4',poster:'/media/product/baklava-detail.jpg.webp',alt:{fa:'ویدیوی مصنوعی تست',en:'Synthetic QA video',ar:'فيديو اختبار اصطناعي',tr:'Yapay test videosu'},classification:'illustrative',source:'Synthetic QA fixture; not product footage',credited_to:'QA',license:'Test only',rights_confirmed:true}]
    await route.fulfill({response,json:data})
  })
  await page.route('**/media/product/qa-video.mp4',route=>route.fulfill({path:resolve('../docs/qa/qa-video22.mp4'),contentType:'video/mp4'}))
  const prefix=locale==='fa'?'':'/'+locale
  await page.goto(prefix+'/about')
  await page.waitForLoadState('networkidle')
  await page.getByRole('navigation',{name:'Main',exact:true}).getByRole('link').first().click()
  await expect(page).toHaveURL(/\/product$/)
  const video=page.getByTestId('product-video')
  await video.scrollIntoViewIfNeeded()
  await expect(video).toBeVisible()
  expect(requests).toEqual([])
  await video.getByRole('button').click()
  await expect(video.locator('video')).toHaveAttribute('preload','none')
  await expect.poll(()=>video.locator('video').evaluate((node:HTMLVideoElement)=>!node.paused&&node.videoWidth===128&&node.currentTime>0)).toBe(true)
  expect(requests.length).toBeGreaterThan(0)
  await expect(video).toContainText('Synthetic QA fixture; not product footage')
  await expect(page.getByRole('main')).toHaveCount(1)
  await video.screenshot({path:info.outputPath(`video-${locale}.png`)})
})

test('storefront shows toman while authoritative quote remains IRR and gallery supports keyboard',async({page})=>{
  await page.goto('/en/product')
  const total=page.locator('.product-checkout__total strong')
  await expect(total).toContainText('toman')
  const quote=await (await fetch(api+'/api/v1/pricing/quote',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({channel:'retail',items:[{product_slug:'damghan-baklava',packaging_code:'economic',weight_g:500,quantity:1}]})})).json()
  expect(quote.currency).toBe('IRR')
  const tabs=page.getByTestId('product-gallery').getByRole('tab')
  await tabs.first().focus();await page.keyboard.press('End')
  await expect(tabs.last()).toBeFocused();await expect(tabs.last()).toHaveAttribute('aria-selected','true')
  await page.keyboard.press('Home');await expect(tabs.first()).toBeFocused()
  expect(await page.evaluate(()=>JSON.parse(document.querySelector('script[type="application/ld+json"]')?.textContent||'{}').image)).toBeUndefined()
})
