import type { Page } from "@playwright/test";

const apiBase = process.env.NUXT_PUBLIC_API_BASE || "http://localhost:8000";

/** Sets access token in localStorage and reloads as a signed-in customer. */
export async function signInCustomer(
  page: Page,
  email = "customer@damghan.com",
  password = "CustomerPass123!",
) {
  const response = await fetch(`${apiBase}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!response.ok) throw new Error(`Login failed: ${response.status}`);
  const data = await response.json();
  await page.goto("/en/login", { waitUntil: "domcontentloaded" });
  await page.evaluate((token) => localStorage.setItem("damghan-access", token), data.access_token);
  if (data.refresh_token) {
    await page.context().addCookies([
      {
        name: "refresh_token",
        value: data.refresh_token,
        url: apiBase.replace(/\/$/, "") + "/",
      },
    ]);
  }
  await page.goto("/en/", { waitUntil: "domcontentloaded" });
}
