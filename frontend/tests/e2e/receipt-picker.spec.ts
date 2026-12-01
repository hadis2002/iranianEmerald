import { test, expect } from "@playwright/test"
import { signInCustomer } from "./helpers/auth"

test("receipt appears on first file selection", async ({ page }) => {
  await signInCustomer(page)
  await page.evaluate(() => localStorage.removeItem("damghan-cart"))
  await page.goto("/en/product")
  await page.getByTestId("add-to-cart").click()
  await expect(page).toHaveURL(/cart/, { timeout: 15000 })
  await page.getByTestId("cart-checkout").click()
  await expect(page.getByTestId("checkout-receipt-input")).toBeVisible({ timeout: 15000 })

  await page.getByTestId("checkout-receipt-input").setInputFiles({
    name: "receipt-first.jpg",
    mimeType: "image/jpeg",
    buffer: Buffer.from([0xff, 0xd8, 0xff, 0xd9]),
  })

  await expect(page.getByRole("button", { name: /Remove selected receipt/i })).toBeVisible({ timeout: 5000 })
  await expect(page.getByTestId("checkout-receipt-preview")).toBeAttached()
})
