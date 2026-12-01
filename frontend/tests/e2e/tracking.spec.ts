import { expect, test } from "@playwright/test";
import { signInCustomer } from "./helpers/auth";

test("logged-in customer sees order number and can open order tracking", async ({ page }) => {
  await signInCustomer(page);
  await page.evaluate(() => localStorage.removeItem("damghan-cart"));
  await page.goto("/en/product");
  await expect(page.getByRole("heading", { level: 1, name: /Baklava/i })).toBeVisible();
  await page.getByTestId("add-to-cart").click();
  await expect(page).toHaveURL(/cart/);
  await page.getByTestId("cart-checkout").click();
  await page.getByPlaceholder("First name").fill("Ali");
  await page.getByPlaceholder("Last name").fill("Rezaei");
  await page.locator("input[type=email]").fill("ali.track@example.com");
  await page.getByPlaceholder("Phone").fill("09120000000");
  await expect(page.getByTestId("loc-country").locator("option[value=IR]")).toHaveCount(1, { timeout: 15000 });
  await page.getByTestId("loc-country").selectOption("IR");
  await page.getByTestId("loc-province").selectOption("tehran");
  await expect(page.getByTestId("loc-city")).toBeEnabled();
  await page.getByTestId("loc-city").selectOption({ index: 1 });
  await page.getByPlaceholder("Address").fill("Valiasr 12");
  await expect(page.getByTestId("checkout-card-number")).toBeVisible({ timeout: 15000 });
  await page.getByTestId("checkout-receipt-input").setInputFiles({
    name: "receipt.jpg",
    mimeType: "image/jpeg",
    buffer: Buffer.from([0xff, 0xd8, 0xff, 0xd9]),
  });
  await page.getByRole("button", { name: /Place order|Submit receipt|Pay/i }).click();
  await page.waitForURL(/confirmation/, { timeout: 45000 });
  const number = (await page.getByTestId("order-number").innerText()).trim();
  expect(number).toMatch(/^DMG/);
  await expect(page.getByTestId("receipt-received")).toBeAttached();
  await page.getByTestId("go-track").click();
  await page.waitForURL(/\/orders\//, { timeout: 15000 });
  await expect(page.locator("h1")).toContainText(number);
});
