# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: matrix.spec.ts >> public interface en light: responsive, locale, theme and hydration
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
    10 × locator resolved to <div class="product-checkout__total">…</div>
       - unexpected value "hidden"

```

```yaml
- link "Skip to content":
  - /url: "#main"
- banner:
  - link "Negin Sabz Iran":
    - /url: /en
  - link "Cart":
    - /url: /en/cart
  - link:
    - /url: /en/login
  - button "Quick actions"
- main:
  - main:
    - region "Damghan Baklava":
      - img "Damghan Baklava"
      - text: Negin Sabz Iran
      - strong: Damghan pistachio and quality almond
      - text: 01 / 04
      - tablist "Damghan Baklava":
        - tab "01" [selected]
        - tab "02"
        - tab "03"
        - tab "04"
    - paragraph: Refinement in every layer
    - heading "Damghan Baklava" [level=1]
    - paragraph: Damghan baklava — delicate, crisp, and rich with pistachio and classic Persian aromatics.
    - list:
      - listitem: ✓Damghan pistachio and quality almond
      - listitem: ✓Natural rosewater, cardamom and saffron
      - listitem: ✓Elegant diamond cuts
    - text: Baklava price per package
    - strong: 900,000 IRR
    - paragraph: Price per kilogram · 1,800,000 IRR
    - group "۱ Weight per package (g) 500 g":
      - text: ۱ Weight per package (g) 500 g
      - radiogroup "Choose weight":
        - radio "250 g":
          - strong: "250"
          - text: g
        - radio "500 g" [checked]:
          - strong: "500"
          - text: g
        - radio "1,000 g":
          - strong: 1,000
          - text: g
        - radio "1,500 g":
          - strong: 1,500
          - text: g
        - radio "2,000 g":
          - strong: 2,000
          - text: g
        - radio "3,000 g":
          - strong: 3,000
          - text: g
        - radio "4,000 g":
          - strong: 4,000
          - text: g
        - radio "5,000 g":
          - strong: 5,000
          - text: g
        - radio "10,000 g":
          - strong: 10,000
          - text: g
      - text: Custom weight (g)
      - textbox "Custom weight (g) g": "500"
      - text: g
      - paragraph: Up to 2000 g per package.
    - group "۲ Packaging 5":
      - text: ۲ Packaging 5
      - radiogroup "Packaging":
        - radio "View larger packaging image Economic Everyday lightweight packaging" [checked]:
          - button "View larger packaging image":
            - img "Economic"
          - strong: Economic
          - text: Everyday lightweight packaging
        - radio "View larger packaging image Nowruz Festive Nowruz gift, up to 2kg + 120,000 IRR":
          - button "View larger packaging image":
            - img "Nowruz"
          - strong: Nowruz
          - text: Festive Nowruz gift, up to 2kg + 120,000 IRR
        - radio "View larger packaging image Organizational Designed for corporate gifting + 180,000 IRR":
          - button "View larger packaging image":
            - img "Organizational"
          - strong: Organizational
          - text: Designed for corporate gifting + 180,000 IRR
        - radio "View larger packaging image Gift Luxury gift presentation + 250,000 IRR":
          - button "View larger packaging image":
            - img "Gift"
          - strong: Gift
          - text: Luxury gift presentation + 250,000 IRR
        - radio "View larger packaging image Luxury Negin Sabz Iran collection packaging + 420,000 IRR":
          - button "View larger packaging image":
            - img "Luxury"
          - strong: Luxury
          - text: Negin Sabz Iran collection packaging + 420,000 IRR
    - group "۳ Number of packages":
      - text: ۳ Number of packages
      - paragraph: How many packages you want to order.
      - button "−" [disabled]
      - strong: "1"
      - button "+"
    - region "What sets it apart":
      - paragraph: Refinement in every layer
      - heading "What sets it apart" [level=2]
      - text: Damghan, a city of pistachio groves and ancient gardens, inspires this baklava. Each layer is shaped with patience.
      - list:
        - listitem: Damghan pistachio and quality almond
        - listitem: Thin, crisp layers
        - listitem: Natural rosewater, cardamom and saffron
        - listitem: Elegant diamond cuts
        - listitem: Crafted for an authentic yet refined experience
    - region "Ingredients":
      - paragraph: ◆ Refinement in every layer ◆
      - heading "Ingredients" [level=2]
      - list:
        - listitem:
          - text: ◆
          - img "Layered dough / Yufka"
          - text: Layered dough / Yufka
        - listitem:
          - text: ◆
          - img "Damghan pistachio powder"
          - text: Damghan pistachio powder
        - listitem:
          - text: ◆
          - img "Almond powder"
          - text: Almond powder
        - listitem:
          - text: ◆
          - img "Butter"
          - text: Butter
        - listitem:
          - text: ◆
          - img "Sugar"
          - text: Sugar
        - listitem:
          - text: ◆
          - img "Rosewater"
          - text: Rosewater
        - listitem:
          - text: ◆
          - img "Cardamom"
          - text: Cardamom
        - listitem:
          - text: ◆
          - img "Saffron"
          - text: Saffron
    - heading "Product information" [level=2]
    - paragraph: Read the ingredient, allergen and cross-contact declarations on your batch. Follow the producer’s storage, opening and expiry instructions. Ask before ordering if information is missing. Report a suspected safety issue with the batch code.
    - group: Temperature, humidity, light and opening instructions
    - text: Total
    - strong: 900,000 IRR
    - button "Add to cart"
- contentinfo:
  - link "Negin Sabz Iran":
    - /url: /en
  - paragraph: A Taste of Authentic Iran
  - paragraph: Damghan baklava with pistachio and almond — for the table, gifting, and the world.
  - navigation "Explore":
    - paragraph: Explore
    - list:
      - listitem:
        - link "Home":
          - /url: /en
      - listitem:
        - link "Sales terms and customer rights":
          - /url: /en/terms
      - listitem:
        - link "About":
          - /url: /en/about
      - listitem:
        - link "Journal":
          - /url: /en/articles
      - listitem:
        - link "Contact":
          - /url: /en/contact
      - listitem:
        - link "Support":
          - /url: /en/support
  - navigation "Shop":
    - paragraph: Shop
    - list:
      - listitem:
        - link "Baklava":
          - /url: /en/product
      - listitem:
        - link "Cart":
          - /url: /en/cart
      - listitem:
        - link "Track order":
          - /url: /en/track-order
  - navigation "Services":
    - paragraph: Services
    - list:
      - listitem:
        - link "Wholesale":
          - /url: /en/wholesale
      - listitem:
        - link "Export":
          - /url: /en/export
  - paragraph: 2026 Negin Sabz Iran. All rights reserved.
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