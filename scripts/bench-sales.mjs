// The only allowed targets are local, isolated QA revisions.
import assert from "node:assert/strict"
import { setTimeout as sleep } from "node:timers/promises"

const revision = Number(process.env.QA_REVISION)
assert.ok(process.env.SALES_SANDBOX === "1" && Number.isInteger(revision) && revision >= 8 && revision <= 30)
const base = "http://127.0.0.1:" + (18080 + revision) + "/api/v1/"
const json = { "Content-Type": "application/json" }
const auth = await fetch(base + "auth/login", {
  method: "POST", headers: json,
  body: JSON.stringify({ email:"admin@damghan.com",password:"AdminPass123!" }),
})
assert.equal(auth.status, 200)
const token = (await auth.json()).access_token
const endpoints = [
  ["products", {}],
  ["pricing/quote", {method:"POST", headers:json, body:JSON.stringify({
    items:[{ packaging_code:"economic",weight_g:500,quantity:1 }],shipping_code:"iran-standard",
  })}],
  ["admin/orders?limit=13", {headers:{Authorization:"Bearer " + token}}],
  ["admin/payments?page=1", {headers:{Authorization:"Bearer " + token}}],
]
async function run(phase, workers, duration, count, pause) {
  const started = performance.now()
  const samples = endpoints.map(() => [])
  const errors = {}
  let index = 0
  async function worker() {
    while (index < count && performance.now()-started < duration) {
      const current = index++ % endpoints.length
      const [path,opts] = endpoints[current]
      const start = performance.now()
      try {
        const res = await fetch(base+path,{...opts, signal:AbortSignal.timeout(10000)})
        if (!res.ok) throw Error("HTTP "+res.status)
        const data = await res.json()
        if (!data || (current === 1 && !(Number(data.total) > 0)) ||
          (current === 2 && data.length !== 13) || (current === 3 && !Array.isArray(data.items))) throw Error("Shape")
        samples[current].push(performance.now()-start)
      } catch(err) {
        const key = path + " " + err.message
        errors[key] = (errors[key] || 0) + 1
      }
      if (pause) await sleep(pause)
    }
  }
  await Promise.all(Array.from({length:workers},worker))
  const seconds = (performance.now()-started)/1000
  const metrics = samples.map((values,i) => {
    values.sort((a,b)=>a-b)
    const p = q => Math.round(values[Math.ceil(q*values.length)-1])
    return {path:endpoints[i][0],count:values.length,p50:p(.5),p95:p(.95),p99:p(.99),max:p(1)}
  })
  console.log(JSON.stringify({phase,workers,seconds:+seconds.toFixed(2),rps:+(index/seconds).toFixed(2),errors,metrics}))
  if (Object.keys(errors).length) process.exitCode = 1
}
await run("warmup",2,15000,24,0)
await run("burst",10,60000,400,0)
await run("steady",3,120000,1500,240)
