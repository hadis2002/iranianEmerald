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
Error: locator.scrollIntoViewIfNeeded: Test timeout of 60000ms exceeded.
Call log:
  - waiting for getByTestId('product-video')

```

# Page snapshot

```yaml
- generic [ref=f1e3]:
  - link "رفتن به محتوا" [ref=f1e4] [cursor=pointer]:
    - /url: "#main"
  - banner [ref=f1e5]:
    - generic [ref=f1e6]:
      - link "نگین سبز ایران" [ref=f1e7] [cursor=pointer]:
        - /url: /
      - navigation "Main" [ref=f1e9]:
        - link "باقلوا" [ref=f1e10] [cursor=pointer]:
          - /url: /product
        - link "عمده" [ref=f1e11] [cursor=pointer]:
          - /url: /wholesale
        - link "صادرات" [ref=f1e12] [cursor=pointer]:
          - /url: /export
        - link "نوشته‌ها" [ref=f1e13] [cursor=pointer]:
          - /url: /articles
        - link "درباره ما" [ref=f1e14] [cursor=pointer]:
          - /url: /about
      - generic [ref=f1e15]:
        - button "ظاهر" [ref=f1e17] [cursor=pointer]
        - link "سبد" [ref=f1e21] [cursor=pointer]:
          - /url: /cart
        - link "ورود" [ref=f1e25] [cursor=pointer]:
          - /url: /login
  - main [ref=f1e29]:
    - generic [ref=f1e30]:
      - generic [ref=f1e31]:
        - region "باقلوا دامغانی" [ref=f1e32]:
          - tabpanel "01" [ref=f1e33]:
            - img "باقلوا دامغانی" [ref=f1e34]
            - generic [ref=f1e36]:
              - generic [ref=f1e37]: نگین سبز ایران
              - strong [ref=f1e38]: پسته دامغان و بادام باکیفیت
            - generic [ref=f1e39]: 01 / 04
          - tablist "باقلوا دامغانی" [ref=f1e40]:
            - tab "01" [selected] [ref=f1e41] [cursor=pointer]
            - tab "02" [ref=f1e43] [cursor=pointer]
            - tab "03" [ref=f1e45] [cursor=pointer]
            - tab "04" [ref=f1e47] [cursor=pointer]
          - paragraph [ref=f1e49]: تصویر معرفی؛ ظاهر نهایی را در پیشنهاد تأیید کنید.
        - generic [ref=f1e50]:
          - generic [ref=f1e51]:
            - paragraph [ref=f1e52]: ظرافت در هر لایه
            - heading "باقلوا دامغانی" [level=1] [ref=f1e54]
            - paragraph [ref=f1e55]: باقلوا دامغانی؛ ظریف، ترد و سرشار از عطر پسته و ادویه‌های اصیل ایرانی.
            - list [ref=f1e56]:
              - listitem [ref=f1e57]: ✓پسته دامغان و بادام باکیفیت
              - listitem [ref=f1e58]: ✓عطر گلاب، هل و زعفران
              - listitem [ref=f1e59]: ✓برش‌های لوزی ظریف
          - generic [ref=f1e60]:
            - generic [ref=f1e61]:
              - generic [ref=f1e62]: قیمت باقلوا برای هر بسته
              - strong [ref=f1e63]: ۹۰٬۰۰۰ تومان
            - paragraph [ref=f1e64]: قیمت هر کیلو · ۱۸۰٬۰۰۰ تومان
          - generic [ref=f1e65]:
            - group "۱ وزن هر بسته (گرم) ۵۰۰ گرم" [ref=f1e66]:
              - generic [ref=f1e67]:
                - generic [ref=f1e68]: ۱
                - generic [ref=f1e69]: وزن هر بسته (گرم)
                - generic [ref=f1e70]: ۵۰۰ گرم
              - radiogroup "انتخاب وزن" [ref=f1e71]:
                - radio "۲۵۰ گرم" [ref=f1e72] [cursor=pointer]:
                  - strong [ref=f1e73]: ۲۵۰
                  - generic [ref=f1e74]: گرم
                - radio "۵۰۰ گرم" [checked] [ref=f1e75] [cursor=pointer]:
                  - strong [ref=f1e76]: ۵۰۰
                  - generic [ref=f1e77]: گرم
                - radio "۱٬۰۰۰ گرم" [ref=f1e78] [cursor=pointer]:
                  - strong [ref=f1e79]: ۱٬۰۰۰
                  - generic [ref=f1e80]: گرم
                - radio "۱٬۵۰۰ گرم" [ref=f1e81] [cursor=pointer]:
                  - strong [ref=f1e82]: ۱٬۵۰۰
                  - generic [ref=f1e83]: گرم
                - radio "۲٬۰۰۰ گرم" [ref=f1e84] [cursor=pointer]:
                  - strong [ref=f1e85]: ۲٬۰۰۰
                  - generic [ref=f1e86]: گرم
                - radio "۳٬۰۰۰ گرم" [ref=f1e87] [cursor=pointer]:
                  - strong [ref=f1e88]: ۳٬۰۰۰
                  - generic [ref=f1e89]: گرم
                - radio "۴٬۰۰۰ گرم" [ref=f1e90] [cursor=pointer]:
                  - strong [ref=f1e91]: ۴٬۰۰۰
                  - generic [ref=f1e92]: گرم
                - radio "۵٬۰۰۰ گرم" [ref=f1e93] [cursor=pointer]:
                  - strong [ref=f1e94]: ۵٬۰۰۰
                  - generic [ref=f1e95]: گرم
                - radio "۱۰٬۰۰۰ گرم" [ref=f1e96] [cursor=pointer]:
                  - strong [ref=f1e97]: ۱۰٬۰۰۰
                  - generic [ref=f1e98]: گرم
              - generic [ref=f1e99]:
                - generic [ref=f1e100]: وزن دلخواه (گرم)
                - generic [ref=f1e101]:
                  - textbox "وزن دلخواه (گرم) گرم" [ref=f1e102]: "500"
                  - generic [ref=f1e103]: گرم
              - paragraph [ref=f1e104]: هر بسته حداکثر ۲۰۰۰ گرم.
            - group "۲ بسته‌بندی 5" [ref=f1e105]:
              - generic [ref=f1e106]:
                - generic [ref=f1e107]: ۲
                - generic [ref=f1e108]: بسته‌بندی
                - generic [ref=f1e109]: "5"
              - radiogroup "بسته‌بندی" [ref=f1e110]:
                - radio "مشاهده تصویر بزرگ‌تر بسته‌بندی اقتصادی بسته‌بندی روزمره و سبک" [checked] [ref=f1e111] [cursor=pointer]:
                  - button "مشاهده تصویر بزرگ‌تر بسته‌بندی" [ref=f1e112]:
                    - img "اقتصادی" [ref=f1e113]
                    - emphasis [ref=f1e114]: ＋
                  - generic [ref=f1e115]:
                    - strong [ref=f1e116]: اقتصادی
                    - generic [ref=f1e117]: بسته‌بندی روزمره و سبک
                - radio "مشاهده تصویر بزرگ‌تر بسته‌بندی نوروز هدیه نوروزی تا ۲ کیلو + ۱۲٬۰۰۰ تومان" [ref=f1e119] [cursor=pointer]:
                  - button "مشاهده تصویر بزرگ‌تر بسته‌بندی" [ref=f1e120]:
                    - img "نوروز" [ref=f1e121]
                    - emphasis [ref=f1e122]: ＋
                  - generic [ref=f1e123]:
                    - strong [ref=f1e124]: نوروز
                    - generic [ref=f1e125]: هدیه نوروزی تا ۲ کیلو
                    - generic [ref=f1e126]: + ۱۲٬۰۰۰ تومان
                - radio "مشاهده تصویر بزرگ‌تر بسته‌بندی سازمانی مناسب سفارش‌های شرکتی + ۱۸٬۰۰۰ تومان" [ref=f1e128] [cursor=pointer]:
                  - button "مشاهده تصویر بزرگ‌تر بسته‌بندی" [ref=f1e129]:
                    - img "سازمانی" [ref=f1e130]
                    - emphasis [ref=f1e131]: ＋
                  - generic [ref=f1e132]:
                    - strong [ref=f1e133]: سازمانی
                    - generic [ref=f1e134]: مناسب سفارش‌های شرکتی
                    - generic [ref=f1e135]: + ۱۸٬۰۰۰ تومان
                - radio "مشاهده تصویر بزرگ‌تر بسته‌بندی هدیه بسته‌بندی لوکس برای هدیه + ۲۵٬۰۰۰ تومان" [ref=f1e137] [cursor=pointer]:
                  - button "مشاهده تصویر بزرگ‌تر بسته‌بندی" [ref=f1e138]:
                    - img "هدیه" [ref=f1e139]
                    - emphasis [ref=f1e140]: ＋
                  - generic [ref=f1e141]:
                    - strong [ref=f1e142]: هدیه
                    - generic [ref=f1e143]: بسته‌بندی لوکس برای هدیه
                    - generic [ref=f1e144]: + ۲۵٬۰۰۰ تومان
                - radio "مشاهده تصویر بزرگ‌تر بسته‌بندی لوکس کلکسیون ویژه نگین سبز ایران + ۴۲٬۰۰۰ تومان" [ref=f1e146] [cursor=pointer]:
                  - button "مشاهده تصویر بزرگ‌تر بسته‌بندی" [ref=f1e147]:
                    - img "لوکس" [ref=f1e148]
                    - emphasis [ref=f1e149]: ＋
                  - generic [ref=f1e150]:
                    - strong [ref=f1e151]: لوکس
                    - generic [ref=f1e152]: کلکسیون ویژه نگین سبز ایران
                    - generic [ref=f1e153]: + ۴۲٬۰۰۰ تومان
            - group "۳ تعداد بسته" [ref=f1e155]:
              - generic [ref=f1e156]:
                - generic [ref=f1e157]: ۳
                - generic [ref=f1e158]: تعداد بسته
              - paragraph [ref=f1e159]: تعداد بسته‌هایی که می‌خواهید سفارش دهید.
              - generic [ref=f1e160]:
                - button "−" [disabled] [ref=f1e161]
                - strong [ref=f1e162]: "1"
                - button "+" [ref=f1e163] [cursor=pointer]
          - generic [ref=f1e164]:
            - generic [ref=f1e165]:
              - generic [ref=f1e166]:
                - text: جمع کل
                - generic [ref=f1e167]: 1 × ۵۰۰ گرم
              - strong [ref=f1e168]: ۹۰٬۰۰۰ تومان
            - button "افزودن به سبد" [ref=f1e169] [cursor=pointer]:
              - generic [ref=f1e171]: ←
            - link "خرید خرد خارجی · دلار" [ref=f1e172] [cursor=pointer]:
              - /url: /wholesale/request?channel=retail
            - paragraph [ref=f1e173]:
              - text: پرداخت کارت‌به‌کارت — پس از ثبت سفارش، اطلاعات واریز و بارگذاری رسید در اختیار شماست.
              - link "راهنمای خرید" [ref=f1e174] [cursor=pointer]:
                - /url: /purchase-guide
      - generic [ref=f1e175]:
        - region [ref=f1e176]:
          - generic [ref=f1e177]:
            - paragraph [ref=f1e178]: ظرافت در هر لایه
            - heading "آنچه این باقلوا را متمایز می‌کند" [level=2] [ref=f1e179]
            - generic [ref=f1e180]: دامغان، شهر پسته و باغ‌های کهن، الهام‌بخش این باقلوا است. هر لایه با دقت و آرامش شکل می‌گیرد.
          - list [ref=f1e181]:
            - listitem [ref=f1e182]:
              - generic [ref=f1e187]: پسته دامغان و بادام باکیفیت
            - listitem [ref=f1e188]:
              - generic [ref=f1e193]: لایه‌های نازک و ترد
            - listitem [ref=f1e194]:
              - generic [ref=f1e199]: عطر گلاب، هل و زعفران
            - listitem [ref=f1e200]:
              - generic [ref=f1e205]: برش‌های لوزی ظریف
            - listitem [ref=f1e206]:
              - generic [ref=f1e210]: تجربه‌ای اصیل با جلوه‌ای لوکس
        - region [ref=f1e211]:
          - generic [ref=f1e212]:
            - paragraph [ref=f1e213]: ◆ ظرافت در هر لایه ◆
            - heading "ترکیبات" [level=2] [ref=f1e214]
          - list [ref=f1e215]:
            - listitem [ref=f1e216]:
              - text: ◆
              - img "خمیر یوفکا" [ref=f1e217]
              - generic [ref=f1e218]: خمیر یوفکا
            - listitem [ref=f1e219]:
              - text: ◆
              - img "پودر پسته دامغان" [ref=f1e220]
              - generic [ref=f1e221]: پودر پسته دامغان
            - listitem [ref=f1e222]:
              - text: ◆
              - img "پودر بادام" [ref=f1e223]
              - generic [ref=f1e224]: پودر بادام
            - listitem [ref=f1e225]:
              - text: ◆
              - img "کره" [ref=f1e226]
              - generic [ref=f1e227]: کره
            - listitem [ref=f1e228]:
              - text: ◆
              - img "شکر" [ref=f1e229]
              - generic [ref=f1e230]: شکر
            - listitem [ref=f1e231]:
              - text: ◆
              - img "گلاب" [ref=f1e232]
              - generic [ref=f1e233]: گلاب
            - listitem [ref=f1e234]:
              - text: ◆
              - img "هل" [ref=f1e235]
              - generic [ref=f1e236]: هل
            - listitem [ref=f1e237]:
              - text: ◆
              - img "زعفران" [ref=f1e238]
              - generic [ref=f1e239]: زعفران
      - generic [ref=f1e240]:
        - heading "شناسنامه محصول" [level=2] [ref=f1e241]
        - paragraph [ref=f1e242]: مواد تشکیل‌دهنده، آلرژن‌ها و احتمال تماس متقاطع را روی برچسب همان سری تولید بررسی کنید. دستور تولیدکننده برای نگهداری، پس از باز کردن و انقضا را رعایت کنید. ابهام را پیش از خرید بپرسید و مشکل بهداشتی را با شماره سری ساخت گزارش کنید.
        - group [ref=f1e243]:
          - generic "دما، رطوبت، نور و شرایط پس از باز کردن" [ref=f1e244] [cursor=pointer]
  - contentinfo [ref=f1e245]:
    - generic [ref=f1e247]:
      - generic [ref=f1e248]:
        - link "نگین سبز ایران" [ref=f1e249] [cursor=pointer]:
          - /url: /
        - paragraph [ref=f1e251]: شیرینی اصیل ایرانی
        - paragraph [ref=f1e252]: باقلوای دامغانی با پسته و بادام — برای سفره، هدیه و جهان.
      - navigation "کاوش" [ref=f1e253]:
        - paragraph [ref=f1e254]: کاوش
        - list [ref=f1e255]:
          - listitem [ref=f1e256]:
            - link "خانه" [ref=f1e257] [cursor=pointer]:
              - /url: /
          - listitem [ref=f1e258]:
            - link "شرایط فروش و حقوق مشتری" [ref=f1e259] [cursor=pointer]:
              - /url: /terms
          - listitem [ref=f1e260]:
            - link "درباره ما" [ref=f1e261] [cursor=pointer]:
              - /url: /about
          - listitem [ref=f1e262]:
            - link "نوشته‌ها" [ref=f1e263] [cursor=pointer]:
              - /url: /articles
          - listitem [ref=f1e264]:
            - link "تماس" [ref=f1e265] [cursor=pointer]:
              - /url: /contact
          - listitem [ref=f1e266]:
            - link "پشتیبانی" [ref=f1e267] [cursor=pointer]:
              - /url: /support
      - navigation "خرید" [ref=f1e268]:
        - paragraph [ref=f1e269]: خرید
        - list [ref=f1e270]:
          - listitem [ref=f1e271]:
            - link "باقلوا" [ref=f1e272] [cursor=pointer]:
              - /url: /product
          - listitem [ref=f1e273]:
            - link "سبد" [ref=f1e274] [cursor=pointer]:
              - /url: /cart
          - listitem [ref=f1e275]:
            - link "پیگیری سفارش" [ref=f1e276] [cursor=pointer]:
              - /url: /track-order
      - navigation "خدمات" [ref=f1e277]:
        - paragraph [ref=f1e278]: خدمات
        - list [ref=f1e279]:
          - listitem [ref=f1e280]:
            - link "عمده" [ref=f1e281] [cursor=pointer]:
              - /url: /wholesale
          - listitem [ref=f1e282]:
            - link "صادرات" [ref=f1e283] [cursor=pointer]:
              - /url: /export
    - generic [ref=f1e285]:
      - paragraph [ref=f1e286]:
        - generic [ref=f1e287]: © 2026
        - generic [ref=f1e288]: نگین سبز ایران. تمامی حقوق محفوظ است.
      - link "IP Geolocation by DB-IP" [ref=f1e289] [cursor=pointer]:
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
  15 |   await page.getByRole('navigation',{name:'Main',exact:true}).getByRole('link').first().click()
  16 |   await expect(page).toHaveURL(/\/product$/)
  17 |   const video=page.getByTestId('product-video')
> 18 |   await video.scrollIntoViewIfNeeded()
     |               ^ Error: locator.scrollIntoViewIfNeeded: Test timeout of 60000ms exceeded.
  19 |   await expect(video).toBeVisible()
  20 |   expect(requests).toEqual([])
  21 |   await video.getByRole('button').click()
  22 |   await expect(video.locator('video')).toHaveAttribute('preload','none')
  23 |   await expect.poll(()=>video.locator('video').evaluate((node:HTMLVideoElement)=>!node.paused&&node.videoWidth===128&&node.currentTime>0)).toBe(true)
  24 |   expect(requests.length).toBeGreaterThan(0)
  25 |   await expect(video).toContainText('Synthetic QA fixture; not product footage')
  26 |   await expect(page.getByRole('main')).toHaveCount(1)
  27 |   await video.screenshot({path:info.outputPath(`video-${locale}.png`)})
  28 | })
  29 | 
  30 | test('storefront shows toman while authoritative quote remains IRR and gallery supports keyboard',async({page})=>{
  31 |   await page.goto('/en/product')
  32 |   const total=page.locator('.product-checkout__total strong')
  33 |   await expect(total).toContainText('toman')
  34 |   const quote=await (await fetch(api+'/api/v1/pricing/quote',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({channel:'retail',items:[{product_slug:'damghan-baklava',packaging_code:'economic',weight_g:500,quantity:1}]})})).json()
  35 |   expect(quote.currency).toBe('IRR')
  36 |   const tabs=page.getByTestId('product-gallery').getByRole('tab')
  37 |   await tabs.first().focus();await page.keyboard.press('End')
  38 |   await expect(tabs.last()).toBeFocused();await expect(tabs.last()).toHaveAttribute('aria-selected','true')
  39 |   await page.keyboard.press('Home');await expect(tabs.first()).toBeFocused()
  40 |   expect(await page.evaluate(()=>JSON.parse(document.querySelector('script[type="application/ld+json"]')?.textContent||'{}').image)).toBeUndefined()
  41 | })
  42 | 
```