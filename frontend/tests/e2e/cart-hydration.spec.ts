import { test, expect } from "@playwright/test"

test("filled cart never flashes empty state on reload", async ({ page }) => {
  await page.goto("/en/product")
  await page.getByTestId("add-to-cart").click()
  await expect(page).toHaveURL(/cart/, { timeout: 15000 })

  const emptyState = page.getByTestId("cart-empty-state")

  for (let i = 0; i < 3; i += 1) {
    await page.reload({ waitUntil: "networkidle" })
    await expect(emptyState).not.toBeVisible({ timeout: 8000 })
    await expect(page.locator(".retail-flow__cart-layout--boot")).toHaveCount(0, { timeout: 15000 })
    await expect(page.getByTestId("cart-layout")).toBeVisible({ timeout: 15000 })
    await expect(page.locator(".retail-flow__line")).toHaveCount(1, { timeout: 15000 })
  }
})

test("genuinely empty cart shows empty state after init", async ({ page }) => {
  await page.addInitScript(() => {
    localStorage.removeItem("damghan-cart")
    delete (globalThis as Record<string, unknown>).__neginSabzCartStore__
  })
  await page.goto("/en/cart", { waitUntil: "networkidle" })
  await expect(page.locator(".retail-flow__cart-layout--boot")).toHaveCount(0, { timeout: 15000 })
  await expect(page.getByTestId("cart-empty-state")).toBeVisible({ timeout: 15000 })
  await expect(page.getByTestId("cart-layout")).toHaveCount(0)
})
