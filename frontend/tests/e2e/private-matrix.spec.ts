import {test,expect} from '@playwright/test'
import {signInCustomer} from './helpers/auth'
import * as accountDetails from '../../i18n/account-details'
test.skip(process.env.SALES_SANDBOX!=='1','Requires isolated QA database')

test('account details have complete four-language keys',()=>{
  for(const language of ['fa','ar','tr'] as const)expect(Object.keys(accountDetails[language]).sort()).toEqual(Object.keys(accountDetails.en).sort())
})
for(const role of ['customer','admin'])for(const locale of ['fa','en','ar','tr'])for(const mode of ['light','dark'])test('private panels '+role+' '+locale+' '+mode,async({page,context},info)=>{
  test.setTimeout(120000)
  await context.addInitScript(value=>localStorage.setItem('damghan-theme',value),mode)
  await signInCustomer(page,role+'@damghan.com',role==='admin'?'AdminPass123!':'CustomerPass123!')
  await context.addCookies([{name:'damghan-lang',value:locale,url:info.project.use.baseURL as string}])
  await page.setViewportSize({width:mode==='light'?390:1024,height:900})
  const errors:string[]=[]
  page.on('pageerror',error=>errors.push(error.message))
  page.on('console',message=>{if(/hydration.*mismatch|hydration node|hydration children/i.test(message.text()))errors.push(message.text())})
  const paths=role==='admin'?['/admin','/admin/packaging','/admin/pricing','/admin/settings']:['/account','/orders','/notifications','/tickets','/wholesale/request']
  for(const path of paths){
    await page.goto((locale==='fa'?'':'/'+locale)+path)
    await page.waitForLoadState('networkidle')
    await expect(page.locator('html')).toHaveAttribute('lang',locale)
    await expect(page.locator('html')).toHaveAttribute('dir',['fa','ar'].includes(locale)?'rtl':'ltr')
    await expect(page.locator('html')).toHaveClass(new RegExp(mode))
    await expect(page.locator('h1')).toBeVisible()
    expect(await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth),path).toBeLessThanOrEqual(2)
    expect(await page.getByRole('main').innerText(),path).not.toMatch(/(?:roomData|research|neg|media|geo|pdf)\.[a-zA-Z]+/)
    if(path==='/account'||path==='/admin')await page.screenshot({path:info.outputPath(`${role}-${locale}-${mode}.png`),fullPage:true})
  }
  expect(errors).toEqual([])
})
