import { expect, test } from "@playwright/test"

const apiBase = process.env.NUXT_PUBLIC_API_BASE || "http://localhost:8000"

test("verified email account can manage email language in responsive RTL and LTR UI", async ({ page, request }, testInfo) => {
  const login = await request.post(`${apiBase}/api/v1/auth/login`, {
    data: { email: "customer@damghan.com", password: "CustomerPass123!" },
  })
  expect(login.ok()).toBeTruthy()
  const token = (await login.json()).access_token
  await page.addInitScript(value => localStorage.setItem("damghan-access", value), token)

  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto("/account", { waitUntil: "networkidle" })
  const card = page.locator(".email-language-card")
  await expect(card).toBeVisible()
  await expect(card.getByText("تنظیمات ایمیل")).toBeVisible()
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl")
  await expect(card.locator('option[value="auto"]')).toHaveText("خودکار (پیش‌فرض)")
  await card.screenshot({ path: testInfo.outputPath("email-language-mobile-fa.png") })

  await page.goto("/en/account", { waitUntil: "networkidle" })
  await expect(page.locator(".email-language-card")).toBeVisible()
  await expect(page.getByText("Email Preferences")).toBeVisible()
  await expect(page.locator("html")).toHaveAttribute("dir", "ltr")
  await page.setViewportSize({ width: 1440, height: 900 })
  await page.locator(".email-language-card").screenshot({ path: testInfo.outputPath("email-language-desktop-en.png") })
})
