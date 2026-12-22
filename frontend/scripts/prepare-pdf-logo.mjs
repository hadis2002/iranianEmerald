import {chromium} from '@playwright/test'
import {mkdir} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
const browser=await chromium.launch({channel:'chrome',headless:true})
try {
  const page=await browser.newPage({viewport:{width:160,height:160},deviceScaleFactor:2})
  await page.goto(new URL('../public/brand-mark.svg',import.meta.url).href)
  const directory=new URL('../../backend/app/assets/',import.meta.url)
  await mkdir(directory,{recursive:true})
  await page.locator('svg').screenshot({path:fileURLToPath(new URL('brand-mark.png',directory)),omitBackground:true})
  console.log('Prepared the existing brand mark for PDF embedding')
} finally {await browser.close()}
