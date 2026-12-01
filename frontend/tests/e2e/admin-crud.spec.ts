import { expect, test } from "@playwright/test";

const apiBase = process.env.NUXT_PUBLIC_API_BASE || "http://localhost:8000";

async function signIn(page: import("@playwright/test").Page, email: string, password: string) {
  const response = await fetch(`${apiBase}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  const data = await response.json();
  await page.goto("/en/login");
  await page.evaluate((token) => localStorage.setItem("damghan-access", token), data.access_token);
  await page.goto("/en/admin");
  await page.waitForURL(/admin/, { timeout: 20000, waitUntil: "commit" });
}

test("unauthenticated visitor cannot open admin studio", async ({ page }) => {
  await page.goto("/en/admin");
  await expect(page).toHaveURL(/login/);
});

test("admin can create FAQ and cannot delete payments or audit logs", async ({ page }) => {
  await signIn(page, "admin@damghan.com", "AdminPass123!");
  await expect(page).toHaveURL(/admin/);
  await page.goto("/en/admin/faq");
  await page.getByTestId("admin-create").click();
  const dialog = page.getByTestId("admin-dialog");
  await expect(dialog).toBeVisible();
  await dialog.locator("input.field").nth(0).fill("atelier");
  await dialog.locator("input.field").nth(1).fill("پرسش استودیو");
  const question = `Studio question ${Date.now()}`;
  await dialog.locator("input.field").nth(2).fill(question);
  await dialog.locator("textarea").first().fill("پاسخ استودیو");
  await dialog.getByRole("button", { name: /^Save$/ }).click();
  await expect(page.getByText(question)).toBeVisible({ timeout: 15000 });
  await page.goto("/en/admin/payments");
  await expect(page.getByText(/financial records/i)).toBeVisible();
  await expect(page.getByRole("button", { name: /^Delete$/ })).toHaveCount(0);
  await page.goto("/en/admin/audit");
  await expect(page.getByRole("button", { name: /^Delete$/ })).toHaveCount(0);
});
