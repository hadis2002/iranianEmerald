import {test,expect} from '@playwright/test'

const api=process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:18021'
for(const locale of ['fa','en','ar','tr']) for(const mode of ['light','dark']) {
  test(`public interface ${locale} ${mode}: responsive, locale, theme and hydration`,async({page,context},info)=>{
    test.setTimeout(120000)
    const prefix=locale==='fa'?'':'/'+locale
    await context.addCookies([{name:'damghan-lang',value:locale,url:info.project.use.baseURL as string}])
    await context.addInitScript(value=>localStorage.setItem('damghan-theme',value),mode)
    await page.setViewportSize({width:mode==='light'?390:1366,height:900})
    const errors:string[]=[]
    page.on('pageerror',error=>errors.push(error.message))
    page.on('console',message=>{if(/hydration.*mismatch|hydration node|hydration children/i.test(message.text())) errors.push(message.text())})
    const articles=await (await fetch(api+'/api/v1/articles?locale='+locale)).json()
    const paths=['/shop','/product','/wholesale','/export','/articles',...(articles[0]?.slug?['/articles/'+articles[0].slug]:[])]
    for(const path of paths) {
      await page.goto(prefix+path)
      await expect(page.locator('html')).toHaveAttribute('dir',['fa','ar'].includes(locale)?'rtl':'ltr')
      await expect(page.locator('html')).toHaveClass(new RegExp(mode))
      await expect(page.locator('h1,h2').first()).toBeVisible()
      await expect(page.getByRole('main')).toHaveCount(1)
      expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth),path).toBeLessThanOrEqual(2)
      if(path==='/product') {
        await expect(page.locator(mode==='light'?'.product-mobile-buy strong':'.product-checkout__total')).toBeVisible()
        for(const img of await page.locator('img[loading="lazy"]').all()) {
          await img.scrollIntoViewIfNeeded()
          await expect.poll(()=>img.evaluate((node:HTMLImageElement)=>node.complete && node.naturalWidth>0)).toBe(true)
        }
        await page.evaluate(()=>window.scrollTo(0,0))
        await page.screenshot({path:info.outputPath(`product-${locale}-${mode}.png`),fullPage:true})
      }
    }
    expect(errors).toEqual([])
  })
}
