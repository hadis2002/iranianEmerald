import { test, expect } from "@playwright/test";

const apiBase = process.env.NUXT_PUBLIC_API_BASE || "http://localhost:8000";

const pages: { path: string; toggles: number }[] = [
  { path: "/en/login", toggles: 0 },
  { path: "/en/register", toggles: 0 },
  { path: "/en/reset-password?token=dev-placeholder", toggles: 2 },
];

test.describe("password show/hide toggles", () => {
  for (const { path, toggles } of pages) {
    test(`${path} has ${toggles} toggle(s)`, async ({ page }) => {
      await page.goto(path);
      const buttons = page.getByTestId("password-visibility-toggle");
      await expect(buttons).toHaveCount(toggles);
      if (!toggles) {
        await expect(page.locator("input[name=phone]")).toBeVisible()
        await expect(page.locator("input[type=password]")).toHaveCount(0)
        return
      }
      const first = buttons.first();
      const input = page.locator('input[name="password"]').first();
      await expect(input).toBeVisible();
      await first.click({ force: true });
      await expect(input).toHaveAttribute("type", "text");
      await first.click({ force: true });
      await expect(input).toHaveAttribute("type", "password");
    });
  }

  test("/en/account change-password toggles", async ({ page }) => {
    const login = await fetch(`${apiBase}/api/v1/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: "customer@damghan.com", password: "CustomerPass123!" }),
    });
    const data = await login.json();
    await page.goto("/en/login");
    await page.evaluate((token) => localStorage.setItem("damghan-access", token), data.access_token);
    await page.goto("/en/account");
    await expect(page.locator(".password-form")).toBeVisible({ timeout: 15000 });
    const buttons = page.getByTestId("password-visibility-toggle");
    await expect(buttons).toHaveCount(2);
  });
});
