// Run only with the isolated sales fixture. Never point at a live server.
import assert from "node:assert/strict"
import { randomUUID } from "node:crypto"

if (process.env.SALES_SANDBOX !== "1") throw new Error("Dedicated sales sandbox required")
const revision = Number(process.env.QA_REVISION)
assert.ok(Number.isInteger(revision) && revision >= 8 && revision <= 30)
const api = "http://127.0.0.1:" + (18080 + revision) + "/api/v1/"
const id = randomUUID()
async function call(path, body, token, expected = 200) {
  const multipart = body instanceof FormData
  const headers = token ? { Authorization: "Bearer " + token } : {}
  if (!multipart) headers["Content-Type"] = "application/json"
  const res = await fetch(api + path, {
    method: body ? "POST" : "GET", headers,
    body: multipart ? body : JSON.stringify(body), signal: AbortSignal.timeout(20000),
  })
  assert.equal(res.status, expected, path + " returned " + res.status)
  return res.json()
}
const email = "customer@damghan.com"
const buyer = (await call("auth/login",{email,password:"CustomerPass123!"})).access_token
const admin = (await call("auth/login",{email:"admin@damghan.com",password:"AdminPass123!"})).access_token
const payload = {
  terms_version:0, customer:{ email,phone:"09120000000" }, shipping_code:"iran-standard", idempotency_key:id,
  address:{full_name:"QA",phone:"09120000000",city:"Tehran",line1:"QA address"},
  items:[{packaging_code:"economic",weight_g:500,quantity:1}],
}
function checkout(data, expected) {
  const form = new FormData()
  form.append("payload",JSON.stringify(data))
  form.append("reference",id)
  form.append("receipt",new Blob([Buffer.from("89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c020000000b4944415478da6364f80f00010501012718e3660000000049454e44ae426082","hex")],{type:"image/png"}),"test.png")
  return call("checkout/complete",form,buyer,expected)
}
const race = fn => Promise.all(Array.from({length:8},fn))
const orders = await race(() => checkout(payload))
const order = orders[0]
assert.ok(order.id)
assert.equal(new Set(orders.map(o => o.id)).size,1)
assert.ok(orders.every(o => o.payments.length === 1))
console.log("8 simultaneous checkout attempts returned one order and one receipt.")
await checkout({...payload,notes:"different"},409)
await checkout({...payload,idempotency_key:randomUUID()},409)
console.log("Changed payload and duplicate receipt on another order both returned 409.")
const paid = await race(() => call("admin/orders/"+order.id+"/receipt/review",
  {action:"approve",received:order.total,verified:true},admin))
assert.ok(paid.every(o => o.status === "confirmed" && o.trade.invoice))
assert.equal(new Set(paid.map(o => o.trade.invoice)).size,1)
const invoices = await call("invoices",undefined,buyer)
assert.equal(invoices.filter(i => i.order_id === order.id && i.status === "final").length,1)
console.log("8 simultaneous approvals returned one invoice number and one final invoice in the buyer account.")
