# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: matrix.spec.ts >> public interface ar light: responsive, locale, theme and hydration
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
    11 × locator resolved to <div class="product-checkout__total">…</div>
       - unexpected value "hidden"

```

```yaml
- link "انتقل إلى المحتوى":
  - /url: "#main"
- banner:
  - link "نگین سبز ایران":
    - /url: /ar
  - link "السلة":
    - /url: /ar/cart
  - link:
    - /url: /ar/login
  - button "إجراءات سريعة"
- main:
  - main:
    - region "بقلاوة دامغان":
      - img "بقلاوة دامغان"
      - text: نگین سبز ایران
      - strong: فستق دامغان ولوز عالي الجودة
      - text: 01 / 04
      - tablist "بقلاوة دامغان":
        - tab "01" [selected]
        - tab "02"
        - tab "03"
        - tab "04"
    - paragraph: رقة في كل طبقة
    - heading "بقلاوة دامغان" [level=1]
    - paragraph: بقلاوة دامغان — رقيقة ومقرمشة وغنية بالفستق والعطور الإيرانية الأصيلة.
    - list:
      - listitem: ✓فستق دامغان ولوز عالي الجودة
      - listitem: ✓ماء ورد وهيل وزعفران
      - listitem: ✓قطع على شكل معين
    - text: سعر البقلاوة لكل طرد
    - strong: ٩٠٠٬٠٠٠ IRR
    - paragraph: السعر للكيلوغرام · ١٬٨٠٠٬٠٠٠ IRR
    - group "۱ وزن كل طرد (غ) 500 غ":
      - text: ۱ وزن كل طرد (غ) 500 غ
      - radiogroup "اختر الوزن":
        - radio "250 غ":
          - strong: "250"
          - text: غ
        - radio "500 غ" [checked]:
          - strong: "500"
          - text: غ
        - radio "1,000 غ":
          - strong: 1,000
          - text: غ
        - radio "1,500 غ":
          - strong: 1,500
          - text: غ
        - radio "2,000 غ":
          - strong: 2,000
          - text: غ
        - radio "3,000 غ":
          - strong: 3,000
          - text: غ
        - radio "4,000 غ":
          - strong: 4,000
          - text: غ
        - radio "5,000 غ":
          - strong: 5,000
          - text: غ
        - radio "10,000 غ":
          - strong: 10,000
          - text: غ
      - text: وزن مخصص (غ)
      - textbox "وزن مخصص (غ) غ": "500"
      - text: غ
      - paragraph: حد أقصى 2000 غ لكل طرد.
    - group "۲ التغليف 5":
      - text: ۲ التغليف 5
      - radiogroup "التغليف":
        - radio "تكبير صورة العبوة اقتصادي تغليف يومي خفيف" [checked]:
          - button "تكبير صورة العبوة":
            - img "اقتصادي"
          - strong: اقتصادي
          - text: تغليف يومي خفيف
        - radio "تكبير صورة العبوة النوروز هدية النوروز حتى ٢ كغ + ١٢٠٬٠٠٠ IRR":
          - button "تكبير صورة العبوة":
            - img "النوروز"
          - strong: النوروز
          - text: هدية النوروز حتى ٢ كغ + ١٢٠٬٠٠٠ IRR
        - radio "تكبير صورة العبوة مؤسسي مناسب للهدايا المؤسسية + ١٨٠٬٠٠٠ IRR":
          - button "تكبير صورة العبوة":
            - img "مؤسسي"
          - strong: مؤسسي
          - text: مناسب للهدايا المؤسسية + ١٨٠٬٠٠٠ IRR
        - radio "تكبير صورة العبوة هدية تقديم فاخر للهدايا + ٢٥٠٬٠٠٠ IRR":
          - button "تكبير صورة العبوة":
            - img "هدية"
          - strong: هدية
          - text: تقديم فاخر للهدايا + ٢٥٠٬٠٠٠ IRR
        - radio "تكبير صورة العبوة فاخر تغليف مجموعة نگین سبز ایران الخاصة + ٤٢٠٬٠٠٠ IRR":
          - button "تكبير صورة العبوة":
            - img "فاخر"
          - strong: فاخر
          - text: تغليف مجموعة نگین سبز ایران الخاصة + ٤٢٠٬٠٠٠ IRR
    - group "۳ عدد الطرود":
      - text: ۳ عدد الطرود
      - paragraph: عدد الطرود التي تريد طلبها.
      - button "−" [disabled]
      - strong: "1"
      - button "+"
    - region "ما يميزها":
      - paragraph: رقة في كل طبقة
      - heading "ما يميزها" [level=2]
      - text: دامغان، مدينة الفستق والحدائق العريقة، تُلهم هذه البقلاوة. تُشكَّل كل طبقة بصبر.
      - list:
        - listitem: فستق دامغان ولوز عالي الجودة
        - listitem: طبقات رقيقة ومقرمشة
        - listitem: ماء ورد وهيل وزعفران
        - listitem: قطع على شكل معين
        - listitem: تجربة أصيلة وراقية
    - region "المكونات":
      - paragraph: ◆ رقة في كل طبقة ◆
      - heading "المكونات" [level=2]
      - list:
        - listitem:
          - text: ◆
          - img "عجين اليوفكا"
          - text: عجين اليوفكا
        - listitem:
          - text: ◆
          - img "مسحوق فستق دامغان"
          - text: مسحوق فستق دامغان
        - listitem:
          - text: ◆
          - img "مسحوق اللوز"
          - text: مسحوق اللوز
        - listitem:
          - text: ◆
          - img "زبدة"
          - text: زبدة
        - listitem:
          - text: ◆
          - img "سكر"
          - text: سكر
        - listitem:
          - text: ◆
          - img "ماء الورد"
          - text: ماء الورد
        - listitem:
          - text: ◆
          - img "هيل"
          - text: هيل
        - listitem:
          - text: ◆
          - img "زعفران"
          - text: زعفران
    - heading "معلومات المنتج" [level=2]
    - paragraph: راجع المكونات ومسببات الحساسية واحتمال التلامس المتبادل على ملصق الدفعة. اتبع تعليمات المنتج للتخزين وما بعد الفتح والصلاحية. استفسر قبل الشراء عند نقص المعلومات وأبلغ عن مشكلة السلامة برقم الدفعة.
    - group: الحرارة والرطوبة والضوء وتعليمات الفتح
    - text: الإجمالي
    - strong: ٩٠٠٬٠٠٠ IRR
    - button "أضف إلى السلة"
- contentinfo:
  - link "نگین سبز ایران":
    - /url: /ar
  - paragraph: حلوى إيرانية أصيلة
  - paragraph: بقلاوة دامغان بالفستق واللوز — للمائدة والهدايا والعالم.
  - navigation "استكشاف":
    - paragraph: استكشاف
    - list:
      - listitem:
        - link "الرئيسية":
          - /url: /ar
      - listitem:
        - link "شروط البيع وحقوق العملاء":
          - /url: /ar/terms
      - listitem:
        - link "من نحن":
          - /url: /ar/about
      - listitem:
        - link "المدونة":
          - /url: /ar/articles
      - listitem:
        - link "تواصل":
          - /url: /ar/contact
      - listitem:
        - link "الدعم":
          - /url: /ar/support
  - navigation "تسوق":
    - paragraph: تسوق
    - list:
      - listitem:
        - link "البقلاوة":
          - /url: /ar/product
      - listitem:
        - link "السلة":
          - /url: /ar/cart
      - listitem:
        - link "تتبع الطلب":
          - /url: /ar/track-order
  - navigation "خدمات":
    - paragraph: خدمات
    - list:
      - listitem:
        - link "الجملة":
          - /url: /ar/wholesale
      - listitem:
        - link "التصدير":
          - /url: /ar/export
  - paragraph: 2026 نگین سبز ایران. جميع الحقوق محفوظة.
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