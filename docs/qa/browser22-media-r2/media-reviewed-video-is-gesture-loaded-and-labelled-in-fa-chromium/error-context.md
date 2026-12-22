# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: media.spec.ts >> reviewed video is gesture-loaded and labelled in fa
- Location: tests\e2e\media.spec.ts:4:43

# Error details

```
Test timeout of 60000ms exceeded.
```

```
Error: page.waitForFunction: Test timeout of 60000ms exceeded.
```

# Page snapshot

```yaml
- generic [ref=e3]:
  - link "رفتن به محتوا" [ref=e4] [cursor=pointer]:
    - /url: "#main"
  - banner [ref=e5]:
    - generic [ref=e6]:
      - link "نگین سبز ایران" [ref=e7] [cursor=pointer]:
        - /url: /
      - navigation "Main" [ref=e9]:
        - link "باقلوا" [ref=e10] [cursor=pointer]:
          - /url: /product
        - link "عمده" [ref=e11] [cursor=pointer]:
          - /url: /wholesale
        - link "صادرات" [ref=e12] [cursor=pointer]:
          - /url: /export
        - link "نوشته‌ها" [ref=e13] [cursor=pointer]:
          - /url: /articles
        - link "درباره ما" [ref=e14] [cursor=pointer]:
          - /url: /about
      - generic [ref=e15]:
        - button "ظاهر" [ref=e17] [cursor=pointer]
        - link "سبد" [ref=e21] [cursor=pointer]:
          - /url: /cart
        - link "ورود" [ref=e25] [cursor=pointer]:
          - /url: /login
  - main [ref=e29]:
    - generic [ref=e30]:
      - generic [ref=e33]:
        - paragraph [ref=e34]: برند شیرینی ایرانی
        - heading "درباره ما" [level=1] [ref=e35]
      - generic [ref=e36]: نگین سبز ایران یک برند شیرینی ایرانی است که باقلوای دامغانی را برای جهان می‌پزد؛ با دقت، اصالت و استاندارد صادرات.
  - contentinfo [ref=e37]:
    - generic [ref=e39]:
      - generic [ref=e40]:
        - link "نگین سبز ایران" [ref=e41] [cursor=pointer]:
          - /url: /
        - paragraph [ref=e43]: شیرینی اصیل ایرانی
        - paragraph [ref=e44]: باقلوای دامغانی با پسته و بادام — برای سفره، هدیه و جهان.
      - navigation "کاوش" [ref=e45]:
        - paragraph [ref=e46]: کاوش
        - list [ref=e47]:
          - listitem [ref=e48]:
            - link "خانه" [ref=e49] [cursor=pointer]:
              - /url: /
          - listitem [ref=e50]:
            - link "شرایط فروش و حقوق مشتری" [ref=e51] [cursor=pointer]:
              - /url: /terms
          - listitem [ref=e52]:
            - link "درباره ما" [ref=e53] [cursor=pointer]:
              - /url: /about
          - listitem [ref=e54]:
            - link "نوشته‌ها" [ref=e55] [cursor=pointer]:
              - /url: /articles
          - listitem [ref=e56]:
            - link "تماس" [ref=e57] [cursor=pointer]:
              - /url: /contact
          - listitem [ref=e58]:
            - link "پشتیبانی" [ref=e59] [cursor=pointer]:
              - /url: /support
      - navigation "خرید" [ref=e60]:
        - paragraph [ref=e61]: خرید
        - list [ref=e62]:
          - listitem [ref=e63]:
            - link "باقلوا" [ref=e64] [cursor=pointer]:
              - /url: /product
          - listitem [ref=e65]:
            - link "سبد" [ref=e66] [cursor=pointer]:
              - /url: /cart
          - listitem [ref=e67]:
            - link "پیگیری سفارش" [ref=e68] [cursor=pointer]:
              - /url: /track-order
      - navigation "خدمات" [ref=e69]:
        - paragraph [ref=e70]: خدمات
        - list [ref=e71]:
          - listitem [ref=e72]:
            - link "عمده" [ref=e73] [cursor=pointer]:
              - /url: /wholesale
          - listitem [ref=e74]:
            - link "صادرات" [ref=e75] [cursor=pointer]:
              - /url: /export
    - generic [ref=e77]:
      - paragraph [ref=e78]:
        - generic [ref=e79]: © 2026
        - generic [ref=e80]: نگین سبز ایران. تمامی حقوق محفوظ است.
      - link "IP Geolocation by DB-IP" [ref=e81] [cursor=pointer]:
        - /url: https://db-ip.com
```

# Test source

```ts
  1  | import {test,expect} from '@playwright/test'
  2  | import {resolve} from 'node:path'
  3  | const api=process.env.NUXT_PUBLIC_API_BASE||'http://localhost:18021'
  4  | for(const locale of ['fa','en','ar','tr'])test('reviewed video is gesture-loaded and labelled in '+locale,async({page},info)=>{
  5  |   const requests:string[]=[]
  6  |   page.on('request',request=>{if(request.url().endsWith('/qa-video.mp4'))requests.push(request.url())})
  7  |   await page.route('**/api/v1/sales/terms',async route=>{
  8  |     const response=await route.fetch(),data=await response.json()
  9  |     data.content.media=[{kind:'video',path:'/media/product/qa-video.mp4',poster:'/media/product/baklava-detail.jpg.webp',alt:{fa:'ویدیوی مصنوعی تست',en:'Synthetic QA video',ar:'فيديو اختبار اصطناعي',tr:'Yapay test videosu'},classification:'illustrative',source:'Synthetic QA fixture; not product footage',credited_to:'QA',license:'Test only',rights_confirmed:true}]
  10 |     await route.fulfill({response,json:data})
  11 |   })
  12 |   await page.route('**/media/product/qa-video.mp4',route=>route.fulfill({path:resolve('../docs/qa/qa-video22.mp4'),contentType:'video/mp4'}))
  13 |   const prefix=locale==='fa'?'':'/'+locale
  14 |   await page.goto(prefix+'/about')
> 15 |   await page.waitForFunction(()=>Boolean((document.querySelector('#__nuxt') as any)?.__vue_app__))
     |              ^ Error: page.waitForFunction: Test timeout of 60000ms exceeded.
  16 |   await page.getByRole('navigation',{name:'Main',exact:true}).getByRole('link').first().click()
  17 |   await expect(page).toHaveURL(/\/product$/)
  18 |   const video=page.getByTestId('product-video')
  19 |   await video.scrollIntoViewIfNeeded()
  20 |   await expect(video).toBeVisible()
  21 |   expect(requests).toEqual([])
  22 |   await video.getByRole('button').click()
  23 |   await expect(video.locator('video')).toHaveAttribute('preload','none')
  24 |   await expect.poll(()=>video.locator('video').evaluate((node:HTMLVideoElement)=>!node.paused&&node.videoWidth===128&&node.currentTime>0)).toBe(true)
  25 |   expect(requests.length).toBeGreaterThan(0)
  26 |   await expect(video).toContainText('Synthetic QA fixture; not product footage')
  27 |   await expect(page.getByRole('main')).toHaveCount(1)
  28 |   await video.screenshot({path:info.outputPath(`video-${locale}.png`)})
  29 | })
  30 | 
  31 | test('storefront shows toman while authoritative quote remains IRR and gallery supports keyboard',async({page})=>{
  32 |   await page.goto('/en/product')
  33 |   const total=page.locator('.product-checkout__total strong')
  34 |   await expect(total).toContainText('toman')
  35 |   const quote=await (await fetch(api+'/api/v1/pricing/quote',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({channel:'retail',items:[{product_slug:'damghan-baklava',packaging_code:'economic',weight_g:500,quantity:1}]})})).json()
  36 |   expect(quote.currency).toBe('IRR')
  37 |   const tabs=page.getByTestId('product-gallery').getByRole('tab')
  38 |   await tabs.first().focus();await page.keyboard.press('End')
  39 |   await expect(tabs.last()).toBeFocused();await expect(tabs.last()).toHaveAttribute('aria-selected','true')
  40 |   await page.keyboard.press('Home');await expect(tabs.first()).toBeFocused()
  41 |   expect(await page.evaluate(()=>JSON.parse(document.querySelector('script[type="application/ld+json"]')?.textContent||'{}').image)).toBeUndefined()
  42 | })
  43 | 
```