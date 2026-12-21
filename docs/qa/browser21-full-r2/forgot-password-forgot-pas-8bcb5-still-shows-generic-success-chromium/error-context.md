# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: forgot-password.spec.ts >> forgot password unknown email still shows generic success
- Location: tests\e2e\forgot-password.spec.ts:32:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByTestId('forgot-success')
Expected: visible
Timeout: 15000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" with timeout 15000ms
  - waiting for getByTestId('forgot-success')

```

```yaml
- link "Skip to content":
  - /url: "#main"
- banner:
  - link "Negin Sabz Iran":
    - /url: /en
  - navigation "Main":
    - link "Baklava":
      - /url: /en/product
    - link "Wholesale":
      - /url: /en/wholesale
    - link "Export":
      - /url: /en/export
    - link "Journal":
      - /url: /en/articles
    - link "About":
      - /url: /en/about
  - button "Appearance"
  - link "Cart":
    - /url: /en/cart
  - link "Sign in":
    - /url: /en/login
- main:
  - article:
    - paragraph: A Taste of Authentic Iran
    - heading "Reset password" [level=1]
    - paragraph: Iranian Emerald
    - text: Email
    - textbox "Email"
    - alert: Enter a valid email address.
    - button "Reset password"
    - paragraph:
      - link "Sign in":
        - /url: /en/login
```

# Test source

```ts
  1  | import { test, expect } from "@playwright/test";
  2  | 
  3  | const apiBase = process.env.NUXT_PUBLIC_API_BASE || "http://localhost:8000";
  4  | 
  5  | async function registerViaApi(email: string, password: string) {
  6  |   const response = await fetch(`${apiBase}/api/v1/auth/register`, {
  7  |     method: "POST",
  8  |     headers: { "Content-Type": "application/json" },
  9  |     body: JSON.stringify({ email, password, first_name: "E2E", last_name: "User", locale: "en" }),
  10 |   });
  11 |   if (!response.ok) {
  12 |     throw new Error(`register failed: ${response.status} ${await response.text()}`);
  13 |   }
  14 | }
  15 | 
  16 | test("forgot password page renders and shows success", async ({ page }) => {
  17 |   await page.goto("/en/forgot-password");
  18 |   await page.locator('input[type="email"]').fill("customer@damghan.com");
  19 |   await page.getByTestId("forgot-submit").click();
  20 |   await expect(page.getByTestId("forgot-success")).toBeVisible({ timeout: 15000 });
  21 | });
  22 | 
  23 | test("forgot password works for newly registered password user", async ({ page }) => {
  24 |   const email = `forgot.${Date.now()}@example.com`;
  25 |   await registerViaApi(email, "Oldpass123!");
  26 |   await page.goto("/en/forgot-password");
  27 |   await page.locator('input[type="email"]').fill(email);
  28 |   await page.getByTestId("forgot-submit").click();
  29 |   await expect(page.getByTestId("forgot-success")).toBeVisible({ timeout: 15000 });
  30 | });
  31 | 
  32 | test("forgot password unknown email still shows generic success", async ({ page }) => {
  33 |   await page.goto("/en/forgot-password");
  34 |   await page.locator('input[type="email"]').fill(`missing.${Date.now()}@example.com`);
  35 |   await page.getByTestId("forgot-submit").click();
> 36 |   await expect(page.getByTestId("forgot-success")).toBeVisible({ timeout: 15000 });
     |                                                    ^ Error: expect(locator).toBeVisible() failed
  37 | });
  38 | 
  39 | test("reset password redirects missing token message", async ({ page }) => {
  40 |   await page.goto("/en/reset-password");
  41 |   await expect(page.getByText(/missing a token|token/i)).toBeVisible();
  42 | });
  43 | 
```