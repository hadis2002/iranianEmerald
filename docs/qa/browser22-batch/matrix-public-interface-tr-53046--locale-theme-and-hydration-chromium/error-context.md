# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: matrix.spec.ts >> public interface tr light: responsive, locale, theme and hydration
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
    12 × locator resolved to <div class="product-checkout__total">…</div>
       - unexpected value "hidden"

```

```yaml
- link "İçeriğe geç":
  - /url: "#main"
- banner:
  - link "Negin Sabz Iran":
    - /url: /tr
  - link "Sepet":
    - /url: /tr/cart
  - link:
    - /url: /tr/login
  - button "Hızlı işlemler"
- main:
  - main:
    - region "Damghan Baklavası":
      - img "Damghan Baklavası"
      - text: Negin Sabz Iran
      - strong: Damghan fıstığı ve kaliteli badem
      - text: 01 / 04
      - tablist "Damghan Baklavası":
        - tab "01" [selected]
        - tab "02"
        - tab "03"
        - tab "04"
    - paragraph: Her katmanda incelik
    - heading "Damghan Baklavası" [level=1]
    - paragraph: Damghan baklavası — ince, çıtır ve antep fıstığı ile İran aromaları.
    - list:
      - listitem: ✓Damghan fıstığı ve kaliteli badem
      - listitem: ✓Gül suyu, kakule ve safran
      - listitem: ✓Zarif dilimler
    - text: Paket başına baklava fiyatı
    - strong: 900.000 IRR
    - paragraph: Kilogram fiyatı · 1.800.000 IRR
    - group "۱ Paket başına ağırlık (g) 500 g":
      - text: ۱ Paket başına ağırlık (g) 500 g
      - radiogroup "Ağırlık seçin":
        - radio "250 g":
          - strong: "250"
          - text: g
        - radio "500 g" [checked]:
          - strong: "500"
          - text: g
        - radio "1.000 g":
          - strong: "1.000"
          - text: g
        - radio "1.500 g":
          - strong: "1.500"
          - text: g
        - radio "2.000 g":
          - strong: "2.000"
          - text: g
        - radio "3.000 g":
          - strong: "3.000"
          - text: g
        - radio "4.000 g":
          - strong: "4.000"
          - text: g
        - radio "5.000 g":
          - strong: "5.000"
          - text: g
        - radio "10.000 g":
          - strong: "10.000"
          - text: g
      - text: Özel ağırlık (g)
      - textbox "Özel ağırlık (g) g": "500"
      - text: g
      - paragraph: Paket başına en fazla 2000 g.
    - group "۲ Ambalaj 5":
      - text: ۲ Ambalaj 5
      - radiogroup "Ambalaj":
        - radio "Ambalaj görselini büyüt Ekonomik Günlük hafif ambalaj" [checked]:
          - button "Ambalaj görselini büyüt":
            - img "Ekonomik"
          - strong: Ekonomik
          - text: Günlük hafif ambalaj
        - radio "Ambalaj görselini büyüt Nevruz Nevruz hediyesi, 2 kg'ye kadar + 120.000 IRR":
          - button "Ambalaj görselini büyüt":
            - img "Nevruz"
          - strong: Nevruz
          - text: Nevruz hediyesi, 2 kg'ye kadar + 120.000 IRR
        - radio "Ambalaj görselini büyüt Kurumsal Kurumsal hediyeler için + 180.000 IRR":
          - button "Ambalaj görselini büyüt":
            - img "Kurumsal"
          - strong: Kurumsal
          - text: Kurumsal hediyeler için + 180.000 IRR
        - radio "Ambalaj görselini büyüt Hediye Lüks hediye sunumu + 250.000 IRR":
          - button "Ambalaj görselini büyüt":
            - img "Hediye"
          - strong: Hediye
          - text: Lüks hediye sunumu + 250.000 IRR
        - radio "Ambalaj görselini büyüt Lüks Negin Sabz Iran koleksiyon ambalajı + 420.000 IRR":
          - button "Ambalaj görselini büyüt":
            - img "Lüks"
          - strong: Lüks
          - text: Negin Sabz Iran koleksiyon ambalajı + 420.000 IRR
    - group "۳ Paket adedi":
      - text: ۳ Paket adedi
      - paragraph: Sipariş etmek istediğiniz paket adedi.
      - button "−" [disabled]
      - strong: "1"
      - button "+"
    - region "Öne çıkanlar":
      - paragraph: Her katmanda incelik
      - heading "Öne çıkanlar" [level=2]
      - text: Fıstık bahçeleriyle tanınan Damghan bu baklavaya ilham verir. Her kat sabırla şekillenir.
      - list:
        - listitem: Damghan fıstığı ve kaliteli badem
        - listitem: İnce çıtır katmanlar
        - listitem: Gül suyu, kakule ve safran
        - listitem: Zarif dilimler
        - listitem: Otantik ve rafine deneyim
    - region "Malzemeler":
      - paragraph: ◆ Her katmanda incelik ◆
      - heading "Malzemeler" [level=2]
      - list:
        - listitem:
          - text: ◆
          - img "Yufka hamuru"
          - text: Yufka hamuru
        - listitem:
          - text: ◆
          - img "Damghan fıstık tozu"
          - text: Damghan fıstık tozu
        - listitem:
          - text: ◆
          - img "Badem tozu"
          - text: Badem tozu
        - listitem:
          - text: ◆
          - img "Tereyağı"
          - text: Tereyağı
        - listitem:
          - text: ◆
          - img "Şeker"
          - text: Şeker
        - listitem:
          - text: ◆
          - img "Gül suyu"
          - text: Gül suyu
        - listitem:
          - text: ◆
          - img "Kakule"
          - text: Kakule
        - listitem:
          - text: ◆
          - img "Safran"
          - text: Safran
    - heading "Ürün bilgileri" [level=2]
    - paragraph: Parti etiketindeki bileşenleri, alerjenleri ve çapraz temas uyarısını inceleyin. Üreticinin saklama, açıldıktan sonra kullanım ve tarih talimatlarını izleyin. Eksik bilgiyi siparişten önce sorun ve güvenlik sorununu parti koduyla bildirin.
    - group: Sıcaklık, nem, ışık ve açıldıktan sonra saklama
    - text: Toplam
    - strong: 900.000 IRR
    - button "Sepete ekle"
- contentinfo:
  - link "Negin Sabz Iran":
    - /url: /tr
  - paragraph: Otantik İran'ın tadı
  - paragraph: Antep fıstığı ve bademli Damgan baklavası — sofraya, hediyeye ve dünyaya.
  - navigation "Keşfet":
    - paragraph: Keşfet
    - list:
      - listitem:
        - link "Ana sayfa":
          - /url: /tr
      - listitem:
        - link "Satış koşulları ve müşteri hakları":
          - /url: /tr/terms
      - listitem:
        - link "Hakkımızda":
          - /url: /tr/about
      - listitem:
        - link "Dergi":
          - /url: /tr/articles
      - listitem:
        - link "İletişim":
          - /url: /tr/contact
      - listitem:
        - link "Destek":
          - /url: /tr/support
  - navigation "Alışveriş":
    - paragraph: Alışveriş
    - list:
      - listitem:
        - link "Baklava":
          - /url: /tr/product
      - listitem:
        - link "Sepet":
          - /url: /tr/cart
      - listitem:
        - link "Sipariş takip":
          - /url: /tr/track-order
  - navigation "Hizmetler":
    - paragraph: Hizmetler
    - list:
      - listitem:
        - link "Toptan":
          - /url: /tr/wholesale
      - listitem:
        - link "İhracat":
          - /url: /tr/export
  - paragraph: 2026 Negin Sabz Iran. Tüm hakları saklıdır.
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