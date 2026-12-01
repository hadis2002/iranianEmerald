import { test, expect } from "@playwright/test";

const apiBase = process.env.NUXT_PUBLIC_API_BASE || "http://localhost:8000";

async function registerViaApi(email: string, password: string) {
  const response = await fetch(`${apiBase}/api/v1/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password, first_name: "E2E", last_name: "User", locale: "en" }),
  });
  if (!response.ok) {
    throw new Error(`register failed: ${response.status} ${await response.text()}`);
  }
}

test("forgot password page renders and shows success", async ({ page }) => {
  await page.goto("/en/forgot-password");
  await page.locator('input[type="email"]').fill("customer@damghan.com");
  await page.getByTestId("forgot-submit").click();
  await expect(page.getByTestId("forgot-success")).toBeVisible({ timeout: 15000 });
});

test("forgot password works for newly registered password user", async ({ page }) => {
  const email = `forgot.${Date.now()}@example.com`;
  await registerViaApi(email, "Oldpass123!");
  await page.goto("/en/forgot-password");
  await page.locator('input[type="email"]').fill(email);
  await page.getByTestId("forgot-submit").click();
  await expect(page.getByTestId("forgot-success")).toBeVisible({ timeout: 15000 });
});

test("forgot password unknown email still shows generic success", async ({ page }) => {
  await page.goto("/en/forgot-password");
  await page.locator('input[type="email"]').fill(`missing.${Date.now()}@example.com`);
  await page.getByTestId("forgot-submit").click();
  await expect(page.getByTestId("forgot-success")).toBeVisible({ timeout: 15000 });
});

test("reset password redirects missing token message", async ({ page }) => {
  await page.goto("/en/reset-password");
  await expect(page.getByText(/missing a token|token/i)).toBeVisible();
});
