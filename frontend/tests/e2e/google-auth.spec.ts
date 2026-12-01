import { test, expect } from "@playwright/test";

const apiBase = process.env.NUXT_PUBLIC_API_BASE || "http://localhost:8000";

async function loginViaApi(email: string, password: string) {
  const response = await fetch(`${apiBase}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  return response.json();
}

test("login page shows continue with Google", async ({ page }) => {
  await page.goto("/en/login");
  await expect(page.getByRole("heading", { name: /Welcome back/i })).toBeVisible();
  await expect(page.getByTestId("google-sign-in")).toBeVisible();
  await expect(page.locator("input[name=email]")).toHaveCount(0);
});

test("legacy seeded user can sign in via API and access account", async ({ page }) => {
  const data = await loginViaApi("customer@damghan.com", "CustomerPass123!");
  await page.goto("/en/login");
  await page.evaluate((token) => localStorage.setItem("damghan-access", token), data.access_token);
  await page.goto("/en/account");
  await expect(page.getByRole("heading", { name: /Account/i })).toBeVisible({ timeout: 15000 });
});

test("register redirects to login", async ({ page }) => {
  await page.goto("/en/register");
  await expect(page).toHaveURL(/login/, { timeout: 10000 });
});
