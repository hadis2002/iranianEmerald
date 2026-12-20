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
  await page.locator("select[name=shipping]").selectOption("iran-standard")
  await page.locator("#checkout-field-postal_code").fill("1234567890")
  await page.locator("input[name=reference]").fill("QA-" + Date.now())
  await page.locator("input[name=paid_on]").fill(new Date().toISOString().slice(0,10))
  await page.getByTestId("loc-province").selectOption("tehran");
  await expect(page.getByTestId("loc-city")).toBeEnabled();
  await page.getByTestId("loc-city").selectOption({ index: 1 });
  await page.getByPlaceholder("Address").fill("Valiasr 12");
  await expect(page.getByTestId("checkout-card-number")).toBeVisible({ timeout: 15000 });
  await page.getByTestId("checkout-receipt-input").setInputFiles({
    name: "receipt.png",
    mimeType: "image/png",
    buffer: Buffer.from("89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c020000000b4944415478da6364f80f00010501012718e3660000000049454e44ae426082","hex"),
  });
  await page.getByTestId("terms-consent").check()
  await page.getByRole("button", { name: /Place order|Submit receipt|Pay/i }).click();
  await page.waitForURL(/confirmation/, { timeout: 45000 });
  const number = (await page.getByTestId("order-number").innerText()).trim();
  expect(number).toMatch(/^DMG/);
  await expect(page.getByTestId("receipt-received")).toBeAttached();
  await page.getByTestId("go-track").click();
  await page.waitForURL(/\/orders\//, { timeout: 15000 });
  await expect(page.locator("h1")).toContainText(number);
});
