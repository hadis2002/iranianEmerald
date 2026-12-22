import {test,expect} from '@playwright/test'
const rules=['EXW','FCA','CPT','CIP','DAP','DPU','DDP','FAS','FOB','CFR','CIF']
for(const locale of ['fa','en','ar','tr']) for(const mode of ['light','dark']) {
  test(`delivery rules ${locale} ${mode}: all responsibilities and readable layout`,async({page},info)=>{
    await page.addInitScript(theme=>localStorage.setItem('damghan-theme',theme),mode)
    await page.setViewportSize({width:mode==='light'?390:1024,height:900})
    const errors:string[]=[]
    page.on('pageerror',error=>errors.push(error.message))
    page.on('console',message=>{if(/hydration.*mismatch/i.test(message.text())) errors.push(message.text())})
    await page.goto((locale==='fa'?'':'/'+locale)+'/delivery-rules')
    await expect(page.locator('html')).toHaveAttribute('dir',['fa','ar'].includes(locale)?'rtl':'ltr')
    const guides=page.getByTestId('incoterm-guide')
    await expect(guides).toHaveCount(11)
    for(const [index,rule] of rules.entries()) {
      const guide=guides.nth(index)
      await expect(guide.locator('summary')).toContainText(rule)
      await guide.locator('summary').click()
      await expect(guide.locator('dl > div')).toHaveCount(5)
      const text=await guide.innerText()
      expect(text).not.toMatch(/delivery\.(risks|costs|cover|notice|summary)/)
      await expect(guide.getByRole('link')).toHaveAttribute('href','https://iccwbo.org/business-solutions/incoterms-rules/')
      expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)).toBeLessThanOrEqual(2)
      await guide.locator('summary').click()
    }
    await guides.nth(3).locator('summary').click()
    await page.screenshot({path:info.outputPath(`delivery-${locale}-${mode}.png`),fullPage:true})
    expect(errors).toEqual([])
  })
}
