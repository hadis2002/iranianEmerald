import { test, expect } from "@playwright/test";
import { signInCustomer } from "./helpers/auth";

test("homepage language and theme", async ({ page }) => {
  await page.goto("/en");
  await expect(page.getByRole("heading", { name: /Damghan Baklava/i })).toBeVisible();
  await page.locator(".preferences-menu .utility-button").click()
  await page.locator(".language-list button").first().click()
  await expect(page.locator("html")).toHaveAttribute("lang","fa")
});

test("product to cart", async ({ page }) => {
  await page.goto("/en/product");
  await expect(page.getByRole("heading", { level: 1, name: /Baklava/i })).toBeVisible();
  await page.getByTestId("add-to-cart").click();
  await expect(page).toHaveURL(/cart/, { timeout: 15000 });
});

test("registration uses the unified OTP login", async ({ page }) => {
  await page.goto("/en/register")
  await expect(page).toHaveURL(/login/)
  await expect(page.locator("input[name=phone]")).toBeVisible()
  await expect(page.getByTestId("google-sign-in")).toBeVisible()
})

test("rtl english turkish", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("lang", /fa|ar|en|tr/);
  await page.goto("/en");
  await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
  await page.goto("/ar");
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await page.goto("/tr");
  await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
});

test("theme dark class", async ({ page }) => {
  await page.goto("/en");
  await page.locator(".preferences-menu .utility-button").click()
  await page.locator(".theme-grid button").nth(1).click()
  await expect(page.locator("html")).toHaveClass(/dark/, { timeout: 10000 });
});

test("mobile product viewport", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/en/product");
  await expect(page.getByRole("heading", { level: 1, name: /Baklava/i })).toBeVisible();
});

test("support faq matcher", async ({ page }) => {
  await page.goto("/en/support");
  await page.getByPlaceholder(/ask|question/i).fill("How do I track my order?");
  await page.getByRole("button", { name: /send/i }).click();
  await expect(page.locator("main")).toContainText(/track|order|number/i);
});

test("wholesale request", async ({ page }) => {
  await signInCustomer(page)
  await page.goto("/en/wholesale/request");
  await page.getByPlaceholder("First name").fill("Reza");
  await page.getByPlaceholder("Company").fill("Shirin Co");
  await page.locator("input[type=email]").fill("reza.e2e@example.com");
  await page.getByPlaceholder("Phone").fill("021111");
  await page.getByTestId('request-next').click()
  await expect(page.getByTestId("loc-country").locator("option[value=IR]")).toHaveCount(1, { timeout: 15000 });
  await page.getByTestId("loc-country").selectOption("IR");
  await page.getByTestId("loc-province").selectOption("tehran");
  await expect(page.getByTestId("loc-city")).toBeEnabled();
  await page.getByTestId("loc-city").selectOption({ index: 1 });
  await page.getByPlaceholder("Address").fill("Tehran warehouse");
  await page.getByTestId('request-next').click()
  await page.getByTestId('request-next').click()
  await page.getByRole("button", { name: /submit/i }).click();
  await expect(page.getByText(/request was submitted|Request received/i)).toBeVisible();
});

test("product packaging options are selectable", async ({ page }) => {
  await page.goto("/en/product");
  const firstPack = page.getByTestId("packaging-select-trigger");
  await expect(firstPack).toBeVisible();
  await expect(firstPack).toHaveAttribute("aria-checked", "true");
  const options = page.getByRole("radio", { name: /.+/ });
  const count = await options.count();
  if (count > 1) {
    await options.nth(1).click();
    await expect(options.nth(1)).toHaveAttribute("aria-checked", "true");
  }
});

test("location combobox uses a searchable custom panel", async ({ page }) => {
  await signInCustomer(page);
  await page.goto("/en/wholesale/request");
  await page.getByPlaceholder('Phone').fill('09120000000')
  await page.getByTestId('request-next').click()
  await expect(page.getByTestId("loc-country").locator("option[value=IR]")).toHaveCount(1, { timeout: 15000 });
  await page.getByTestId("loc-country-trigger").click();
  const panel = page.getByTestId("app-select-panel");
  await expect(panel).toBeVisible();
  await expect(panel.locator("input[type=search]")).toBeVisible();
  await panel.locator("input[type=search]").fill("turk");
  await expect(panel.locator(".app-select-option").first()).toContainText(/Türk|Turk/i);
});

test("retail checkout with receipt", async ({ page }) => {
  await signInCustomer(page);
  await page.evaluate(() => localStorage.removeItem("damghan-cart"));
  await page.goto("/en/product");
  await expect(page.getByRole("heading", { level: 1, name: /Baklava/i })).toBeVisible();
  await page.getByTestId("add-to-cart").click();
  await expect(page).toHaveURL(/cart/, { timeout: 15000 });
  await expect(page.getByTestId("cart-checkout")).toBeVisible({ timeout: 15000 });
  await page.getByTestId("cart-checkout").click();
  await page.getByPlaceholder("First name").fill("Ali");
  await page.getByPlaceholder("Last name").fill("Rezaei");
  await page.locator("input[type=email]").fill("ali.e2e@example.com");
  await page.getByPlaceholder("Phone").fill("09120000000");
  await page.locator("select[name=shipping]").selectOption("iran-standard")
  await expect(page.getByTestId("loc-province")).toBeVisible({ timeout: 15000 });
  await page.getByTestId("loc-province").selectOption("tehran");
  await expect(page.getByTestId("loc-city")).toBeEnabled();
  await page.getByTestId("loc-city").selectOption({ index: 1 });
  await page.getByPlaceholder("Address").fill("Valiasr 12");
  await page.locator("#checkout-field-postal_code").fill("1234567890");
  await expect(page.getByTestId("checkout-card-number")).toBeVisible({ timeout: 30000 });
  await page.locator("input[name=reference]").fill("QA-" + Date.now())
  await page.locator("input[name=paid_on]").fill(new Date().toISOString().slice(0,10))
  await page.locator("#checkout-receipt input[type=file]").setInputFiles({
    name: "receipt.png",
    mimeType: "image/png",
    buffer: Buffer.from("89504e470d0a1a0a0000000d4948445200000001000000010804000000b51c0c020000000b4944415478da6364f80f00010501012718e3660000000049454e44ae426082","hex"),
  });
  await page.getByTestId("terms-consent").check()
  await page.getByRole("button", { name: /Place order|Submit receipt|Pay/i }).click();
  await page.waitForURL(/confirmation/, { timeout: 15000 })
  await expect(page.getByTestId("receipt-received")).toBeAttached()
})
