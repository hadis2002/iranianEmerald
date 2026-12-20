const {chromium}=require('playwright')
;(async()=>{
const host='http://127.0.0.1:18080/api/v1'
const options={method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({items:Array.from({length:5},()=>({packaging_code:'economic',weight_g:500,quantity:1}))})}
let errors=0,times=[]
let start=performance.now()
for(let i=0;i<100;i++){
const t=performance.now()
const res=await fetch(host+'/pricing/quote',options)
await res.text()
if(!res.ok) errors++
times.push(performance.now()-t)
}
times.sort((a,b)=>a-b)
console.log({errors,rps:100000/(performance.now()-start),p50:times[49],p95:times[94],p99:times[98]})
const browser=await chromium.launch({channel:'chrome'})
const page=await browser.newPage()
for(const path of ['/en/product','/fa','/en/admin/orders']){
let requests=0
page.removeAllListeners('request')
page.on('request',()=>requests++)
await page.goto('http://localhost:13000'+path)
await page.waitForTimeout(1700)
console.log(path,page.url(),requests,await page.evaluate(()=>[performance.getEntriesByType('navigation')[0].loadEventEnd,...['.js','.png','.webp'].map(ext=>performance.getEntriesByType('resource').filter(r=>r.name.includes(ext)).reduce((n,r)=>n+r.transferSize,0))]))
}
await browser.close()
})()
