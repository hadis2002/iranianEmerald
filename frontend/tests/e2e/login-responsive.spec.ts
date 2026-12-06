import { expect, test } from "@playwright/test"

const cases = [
  { name: "desktop", width: 1440, height: 900 },
  { name: "tablet", width: 768, height: 1024 },
  { name: "mobile", width: 390, height: 844 },
  { name: "small-mobile", width: 360, height: 800 },
]

for (const viewport of cases) {
  test(`compact login is responsive on ${viewport.name}`, async ({ page }) => {
    await page.setViewportSize(viewport)
    await page.goto("/login", { waitUntil: "networkidle" })
    await expect(page.getByRole("heading", { name: "خوش آمدید" })).toBeVisible()
    await expect(page.getByTestId("google-sign-in")).toBeVisible()
    await expect(page.locator("input[name=phone]")).toBeVisible()
    const metrics = await page.evaluate(() => ({
      overflow: document.documentElement.scrollWidth - innerWidth,
      height: document.querySelector(".login-card")?.getBoundingClientRect().height || 0,
    }))
    expect(metrics.overflow).toBeLessThanOrEqual(1)
    expect(metrics.height).toBeLessThanOrEqual(viewport.height)
    await page.screenshot({ path: `../test-results/login-${viewport.name}.png`, fullPage: true })
  })
}

test("OTP supports Persian digits, paste and resend countdown", async ({ page }) => {
  await page.goto("/login")
  await page.route("**/api/v1/auth/otp/request", async route => {
    await route.fulfill({ json: { challenge_id: "test", expires_in: 120, resend_after: 60, delivery: "development", development_code: "123456" } })
  })
  await page.locator("input[name=phone]").fill("09123456789")
  await page.getByRole("button", { name: "دریافت کد تأیید" }).click()
  const boxes = page.locator(".otp-grid input")
  await expect(boxes).toHaveCount(6)
  await boxes.first().evaluate((element) => {
    const input = element as HTMLInputElement
    input.value = "۱۲۳۴۵۶"
    input.dispatchEvent(new Event("input", { bubbles: true }))
  })
  await expect(boxes.nth(0)).toHaveValue("1")
  await expect(boxes.nth(5)).toHaveValue("6")
  await expect(page.getByRole("button", { name: /ارسال دوباره تا ۶?0|ارسال دوباره تا 60/ })).toBeDisabled()
})

test("Google errors are consumed from the URL and isolated from email and mobile", async ({ page }) => {
  await page.goto("/login?error=google_auth_failed&redirect=%2Fadmin&campaign=auth")
  await expect(page.getByRole("alert")).toBeVisible()
  await expect(page).not.toHaveURL(/error=/)
  await expect(page).toHaveURL(/redirect=\/admin/)
  await expect(page).toHaveURL(/campaign=auth/)

  await page.getByRole("tab", { name: "ایمیل" }).click()
  await expect(page.getByRole("alert")).toHaveCount(0)
  await page.reload()
  await expect(page.getByRole("alert")).toHaveCount(0)
  await expect(page).toHaveURL(/redirect=\/admin/)
})

test("method errors clear on edit and delayed inactive responses are ignored", async ({ page }) => {
  let delayed = false
  await page.route("**/api/v1/auth/otp/request", async route => {
    if (!delayed) {
      delayed = true
      await new Promise(resolve => setTimeout(resolve, 300))
    }
    await route.fulfill({
      status: 429,
      contentType: "application/json",
      json: { code: "rate_limited", message: "Too many requests", details: { retry_after: 60 } },
    })
  })
  await page.goto("/login")
  await page.locator("input[name=phone]").fill("09123456789")
  await page.locator("form.compact-form").evaluate((form: HTMLFormElement) => form.requestSubmit())
  await page.getByRole("tab", { name: "ایمیل" }).click()
  await page.waitForTimeout(500)
  await expect(page.getByRole("alert")).toHaveCount(0)

  await page.locator("input[name=email]").fill("admin@example.com")
  await page.getByRole("button", { name: "دریافت کد تأیید" }).click()
  await expect(page.getByRole("alert")).toBeVisible()
  await page.locator("input[name=email]").fill("changed@example.com")
  await expect(page.getByRole("alert")).toHaveCount(0)
})
