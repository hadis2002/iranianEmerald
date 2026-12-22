# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: matrix.spec.ts >> public interface fa light: responsive, locale, theme and hydration
- Location: tests\e2e\matrix.spec.ts:5:3

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator:  locator('.product-checkout__total')
Expected: visible
Received: hidden
Timeout:  5000ms

Call log:
  - Expect "toBeVisible" with timeout 5000ms
  - waiting for locator('.product-checkout__total')
    8 × locator resolved to <div class="product-checkout__total">…</div>
      - unexpected value "hidden"

```

```yaml
- link "رفتن به محتوا":
  - /url: "#main"
- banner:
  - link "نگین سبز ایران":
    - /url: /
  - link "سبد":
    - /url: /cart
  - link:
    - /url: /login
  - button "دسترسی سریع"
- main:
  - main:
    - region "باقلوا دامغانی":
      - img "باقلوا دامغانی"
      - text: نگین سبز ایران
      - strong: پسته دامغان و بادام باکیفیت
      - text: 01 / 04
      - tablist "باقلوا دامغانی":
        - tab "01" [selected]
        - tab "02"
        - tab "03"
        - tab "04"
    - paragraph: ظرافت در هر لایه
    - heading "باقلوا دامغانی" [level=1]
    - paragraph: باقلوا دامغانی؛ ظریف، ترد و سرشار از عطر پسته و ادویه‌های اصیل ایرانی.
    - list:
      - listitem: ✓پسته دامغان و بادام باکیفیت
      - listitem: ✓عطر گلاب، هل و زعفران
      - listitem: ✓برش‌های لوزی ظریف
    - text: قیمت باقلوا برای هر بسته
    - strong: ۹۰۰٬۰۰۰ ریال
    - paragraph: قیمت هر کیلو · ۱٬۸۰۰٬۰۰۰ ریال
    - group "۱ وزن هر بسته (گرم) ۵۰۰ گرم":
      - text: ۱ وزن هر بسته (گرم) ۵۰۰ گرم
      - radiogroup "انتخاب وزن":
        - radio "۲۵۰ گرم":
          - strong: ۲۵۰
          - text: گرم
        - radio "۵۰۰ گرم" [checked]:
          - strong: ۵۰۰
          - text: گرم
        - radio "۱٬۰۰۰ گرم":
          - strong: ۱٬۰۰۰
          - text: گرم
        - radio "۱٬۵۰۰ گرم":
          - strong: ۱٬۵۰۰
          - text: گرم
        - radio "۲٬۰۰۰ گرم":
          - strong: ۲٬۰۰۰
          - text: گرم
        - radio "۳٬۰۰۰ گرم":
          - strong: ۳٬۰۰۰
          - text: گرم
        - radio "۴٬۰۰۰ گرم":
          - strong: ۴٬۰۰۰
          - text: گرم
        - radio "۵٬۰۰۰ گرم":
          - strong: ۵٬۰۰۰
          - text: گرم
        - radio "۱۰٬۰۰۰ گرم":
          - strong: ۱۰٬۰۰۰
          - text: گرم
      - text: وزن دلخواه (گرم)
      - textbox "وزن دلخواه (گرم) گرم": "500"
      - text: گرم
      - paragraph: هر بسته حداکثر ۲۰۰۰ گرم.
    - group "۲ بسته‌بندی 5":
      - text: ۲ بسته‌بندی 5
      - radiogroup "بسته‌بندی":
        - radio "مشاهده تصویر بزرگ‌تر بسته‌بندی اقتصادی بسته‌بندی روزمره و سبک" [checked]:
          - button "مشاهده تصویر بزرگ‌تر بسته‌بندی":
            - img "اقتصادی"
          - strong: اقتصادی
          - text: بسته‌بندی روزمره و سبک
        - radio "مشاهده تصویر بزرگ‌تر بسته‌بندی نوروز هدیه نوروزی تا ۲ کیلو + ۱۲۰٬۰۰۰ ریال":
          - button "مشاهده تصویر بزرگ‌تر بسته‌بندی":
            - img "نوروز"
          - strong: نوروز
          - text: هدیه نوروزی تا ۲ کیلو + ۱۲۰٬۰۰۰ ریال
        - radio "مشاهده تصویر بزرگ‌تر بسته‌بندی سازمانی مناسب سفارش‌های شرکتی + ۱۸۰٬۰۰۰ ریال":
          - button "مشاهده تصویر بزرگ‌تر بسته‌بندی":
            - img "سازمانی"
          - strong: سازمانی
          - text: مناسب سفارش‌های شرکتی + ۱۸۰٬۰۰۰ ریال
        - radio "مشاهده تصویر بزرگ‌تر بسته‌بندی هدیه بسته‌بندی لوکس برای هدیه + ۲۵۰٬۰۰۰ ریال":
          - button "مشاهده تصویر بزرگ‌تر بسته‌بندی":
            - img "هدیه"
          - strong: هدیه
          - text: بسته‌بندی لوکس برای هدیه + ۲۵۰٬۰۰۰ ریال
        - radio "مشاهده تصویر بزرگ‌تر بسته‌بندی لوکس کلکسیون ویژه نگین سبز ایران + ۴۲۰٬۰۰۰ ریال":
          - button "مشاهده تصویر بزرگ‌تر بسته‌بندی":
            - img "لوکس"
          - strong: لوکس
          - text: کلکسیون ویژه نگین سبز ایران + ۴۲۰٬۰۰۰ ریال
    - group "۳ تعداد بسته":
      - text: ۳ تعداد بسته
      - paragraph: تعداد بسته‌هایی که می‌خواهید سفارش دهید.
      - button "−" [disabled]
      - strong: "1"
      - button "+"
    - region "آنچه این باقلوا را متمایز می‌کند":
      - paragraph: ظرافت در هر لایه
      - heading "آنچه این باقلوا را متمایز می‌کند" [level=2]
      - text: دامغان، شهر پسته و باغ‌های کهن، الهام‌بخش این باقلوا است. هر لایه با دقت و آرامش شکل می‌گیرد.
      - list:
        - listitem: پسته دامغان و بادام باکیفیت
        - listitem: لایه‌های نازک و ترد
        - listitem: عطر گلاب، هل و زعفران
        - listitem: برش‌های لوزی ظریف
        - listitem: تجربه‌ای اصیل با جلوه‌ای لوکس
    - region "ترکیبات":
      - paragraph: ◆ ظرافت در هر لایه ◆
      - heading "ترکیبات" [level=2]
      - list:
        - listitem:
          - text: ◆
          - img "خمیر یوفکا"
          - text: خمیر یوفکا
        - listitem:
          - text: ◆
          - img "پودر پسته دامغان"
          - text: پودر پسته دامغان
        - listitem:
          - text: ◆
          - img "پودر بادام"
          - text: پودر بادام
        - listitem:
          - text: ◆
          - img "کره"
          - text: کره
        - listitem:
          - text: ◆
          - img "شکر"
          - text: شکر
        - listitem:
          - text: ◆
          - img "گلاب"
          - text: گلاب
        - listitem:
          - text: ◆
          - img "هل"
          - text: هل
        - listitem:
          - text: ◆
          - img "زعفران"
          - text: زعفران
    - heading "شناسنامه محصول" [level=2]
    - paragraph: مواد تشکیل‌دهنده، آلرژن‌ها و احتمال تماس متقاطع را روی برچسب همان سری تولید بررسی کنید. دستور تولیدکننده برای نگهداری، پس از باز کردن و انقضا را رعایت کنید. ابهام را پیش از خرید بپرسید و مشکل بهداشتی را با شماره سری ساخت گزارش کنید.
    - group: دما، رطوبت، نور و شرایط پس از باز کردن
    - text: جمع کل
    - strong: ۹۰۰٬۰۰۰ ریال
    - button "افزودن به سبد"
- contentinfo:
  - link "نگین سبز ایران":
    - /url: /
  - paragraph: شیرینی اصیل ایرانی
  - paragraph: باقلوای دامغانی با پسته و بادام — برای سفره، هدیه و جهان.
  - navigation "کاوش":
    - paragraph: کاوش
    - list:
      - listitem:
        - link "خانه":
          - /url: /
      - listitem:
        - link "شرایط فروش و حقوق مشتری":
          - /url: /terms
      - listitem:
        - link "درباره ما":
          - /url: /about
      - listitem:
        - link "نوشته‌ها":
          - /url: /articles
      - listitem:
        - link "تماس":
          - /url: /contact
      - listitem:
        - link "پشتیبانی":
          - /url: /support
  - navigation "خرید":
    - paragraph: خرید
    - list:
      - listitem:
        - link "باقلوا":
          - /url: /product
      - listitem:
        - link "سبد":
          - /url: /cart
      - listitem:
        - link "پیگیری سفارش":
          - /url: /track-order
  - navigation "خدمات":
    - paragraph: خدمات
    - list:
      - listitem:
        - link "عمده":
          - /url: /wholesale
      - listitem:
        - link "صادرات":
          - /url: /export
  - paragraph: 2026 نگین سبز ایران. تمامی حقوق محفوظ است.
  - link "IP Geolocation by DB-IP":
    - /url: https://db-ip.com
```

# Test source

```ts
  1  | import {test,expect} from '@playwright/test'
  2  | 
  3  | const api=process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:18021'
  4  | for(const locale of ['fa','en','ar','tr']) for(const mode of ['light','dark']) {
  5  |   test(`public interface ${locale} ${mode}: responsive, locale, theme and hydration`,async({page,context},info)=>{
  6  |     test.setTimeout(120000)
  7  |     const prefix=locale==='fa'?'':'/'+locale
  8  |     await context.addCookies([{name:'damghan-lang',value:locale,url:info.project.use.baseURL as string}])
  9  |     await context.addInitScript(value=>localStorage.setItem('damghan-theme',value),mode)
  10 |     await page.setViewportSize({width:mode==='light'?390:1366,height:900})
  11 |     const errors:string[]=[]
  12 |     page.on('pageerror',error=>errors.push(error.message))
  13 |     page.on('console',message=>{if(/hydration.*mismatch|hydration node|hydration children/i.test(message.text())) errors.push(message.text())})
  14 |     const articles=await (await fetch(api+'/api/v1/articles?locale='+locale)).json()
  15 |     const paths=['/shop','/product','/wholesale','/export','/articles',...(articles[0]?.slug?['/articles/'+articles[0].slug]:[])]
  16 |     for(const path of paths) {
  17 |       await page.goto(prefix+path)
  18 |       await expect(page.locator('html')).toHaveAttribute('dir',['fa','ar'].includes(locale)?'rtl':'ltr')
  19 |       await expect(page.locator('html')).toHaveClass(new RegExp(mode))
  20 |       await expect(page.locator('h1,h2').first()).toBeVisible()
  21 |       expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth),path).toBeLessThanOrEqual(2)
  22 |       if(path==='/product') {
> 23 |         await expect(page.locator('.product-checkout__total')).toBeVisible()
     |                                                                ^ Error: expect(locator).toBeVisible() failed
  24 |         for(const img of await page.locator('img[loading="lazy"]').all()) {
  25 |           await img.scrollIntoViewIfNeeded()
  26 |           await expect.poll(()=>img.evaluate((node:HTMLImageElement)=>node.complete && node.naturalWidth>0)).toBe(true)
  27 |         }
  28 |         await page.evaluate(()=>window.scrollTo(0,0))
  29 |         await page.screenshot({path:info.outputPath(`product-${locale}-${mode}.png`),fullPage:true})
  30 |       }
  31 |     }
  32 |     expect(errors).toEqual([])
  33 |   })
  34 | }
  35 | 
```