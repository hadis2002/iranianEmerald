import { test, expect } from "@playwright/test";

async function gridInfo(page: import("@playwright/test").Page) {
  return page.getByTestId("cart-layout").evaluate((el) => {
    const style = getComputedStyle(el)
    return {
      display: style.display,
      gridTemplateColumns: style.gridTemplateColumns,
      childCount: el.children.length,
    }
  })
}

test("cart layout stays two-column on desktop after reload", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 })
  await page.goto("/en/product", { waitUntil: "domcontentloaded" })
  await expect(page.getByRole("heading", { level: 1, name: /Baklava/i })).toBeVisible({ timeout: 15000 })
  await page.getByTestId("add-to-cart").click()
  await expect(page).toHaveURL(/cart/, { timeout: 15000 })
  await expect(page.getByTestId("cart-layout")).toBeVisible({ timeout: 15000 })
  const before = await gridInfo(page)
  expect(before.display).toBe("grid")
  expect(before.childCount).toBe(2)

  for (let i = 0; i < 3; i += 1) {
    await page.reload({ waitUntil: "networkidle" })
    await expect(page.locator(".retail-flow__cart-layout--boot")).toHaveCount(0, { timeout: 15000 })
    await expect(page.getByTestId("cart-layout")).toBeVisible({ timeout: 15000 })
    await expect(page.locator(".retail-flow__line")).toHaveCount(1, { timeout: 15000 })
    const pass = await gridInfo(page)
    expect(pass.display).toBe("grid")
    expect(pass.childCount).toBe(2)
    expect(pass.gridTemplateColumns.split(" ").length).toBeGreaterThanOrEqual(2)
  }

  const after = await gridInfo(page)
  expect(after.display).toBe("grid")
  expect(after.childCount).toBe(2)
  expect(after.gridTemplateColumns.split(" ").length).toBeGreaterThanOrEqual(2)
})

test("cart layout stacks on mobile", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto("/en/product")
  await page.locator(".product-mobile-buy button").click()
  await expect(page.getByTestId("cart-layout")).toBeVisible({ timeout: 15000 })
  const mobile = await gridInfo(page)
  expect(mobile.display).toBe("grid")
  expect(mobile.gridTemplateColumns.split(" ").length).toBe(1)
})
