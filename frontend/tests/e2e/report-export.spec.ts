import {test,expect} from '@playwright/test'
import {signInCustomer} from './helpers/auth'
import {readFile} from 'node:fs/promises'

test.skip(process.env.SALES_SANDBOX!=='1','Requires isolated QA database')
test('admin downloads real filtered UTF-8 order CSV',async({page})=>{
  await signInCustomer(page,'admin@damghan.com','AdminPass123!')
  await page.goto('/en/admin/orders?status=confirmed')
  await page.getByText('Export order report',{exact:true}).click()
  const downloading=page.waitForEvent('download')
  await page.getByRole('button',{name:'Download CSV',exact:true}).click()
  const file=await downloading
  expect(file.suggestedFilename()).toBe('orders-en.csv')
  const text=await readFile((await file.path())!,'utf8')
  expect(text).toContain('Order,Channel,Status,Currency')
  expect(text).not.toContain('customer@damghan.com')
  for(const line of text.trim().split('\n').slice(1)) expect(line).toContain(',confirmed,')
})
