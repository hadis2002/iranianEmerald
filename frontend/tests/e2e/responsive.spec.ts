import { expect, test } from "@playwright/test";

const paths = [
  "/en",
  "/en/product",
  "/en/cart",
  "/en/checkout",
  "/en/wholesale",
  "/en/export",
  "/en/support",
  "/en/about",
  "/en/login",
  "/en/articles",
  "/en/contact",
  "/",
  "/ar",
];

async function extraWidth(page: import("@playwright/test").Page) {
  return page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
}

test.describe("responsive overflow", () => {
  test.setTimeout(180000);

  for (const width of [320, 768, 1024]) {
    test(`key pages at ${width}px`, async ({ page }) => {
      await page.setViewportSize({ width, height: 844 });
      for (const path of paths) {
        await page.goto(path, { waitUntil: "domcontentloaded" });
        expect.soft(await extraWidth(page), `${path} at ${width}`).toBeLessThanOrEqual(2);
      }
    });
  }

  for (const width of [360, 375, 390, 414, 480, 600, 820, 1280, 1366, 1440, 1600, 1920, 2560]) {
    test(`home and product at ${width}px`, async ({ page }) => {
      await page.setViewportSize({ width, height: width >= 1600 ? 1080 : 844 });
      for (const path of ["/en", "/en/product", "/"]) {
        await page.goto(path, { waitUntil: "domcontentloaded" });
        expect.soft(await extraWidth(page), `${path} at ${width}`).toBeLessThanOrEqual(2);
      }
    });
  }
});

test("mobile menu opens at 375", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto("/en");
  await page.getByTestId("menu-toggle").click();
  await expect(page.getByTestId("nav-wholesale")).toBeVisible();
});

test("admin dashboard usable at 320", async ({ page }) => {
  test.setTimeout(90000);
  await page.setViewportSize({ width: 320, height: 844 });
  await page.goto("/en/login");
  await page.locator("input[name=email]").fill("admin@damghan.com");
  await page.locator("input[name=password]").fill("AdminPass123!");
  await page.locator("main form").getByRole("button", { name: /Sign in/i }).click();
  await page.waitForURL(/admin/, { timeout: 20000, waitUntil: "commit" });
  const extra = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(extra).toBeLessThanOrEqual(2);
  await page.locator("button").filter({ hasText: "☰" }).first().click();
  await expect(page.getByRole("link", { name: /^Orders$/i }).first()).toBeVisible();
});

test("admin dashboard usable at 1024", async ({ page }) => {
  await page.setViewportSize({ width: 1024, height: 768 });
  await page.goto("/en/login");
  await page.locator("input[name=email]").fill("admin@damghan.com");
  await page.locator("input[name=password]").fill("AdminPass123!");
  await page.locator("main form").getByRole("button", { name: /Sign in/i }).click();
  await page.waitForURL(/admin/, { timeout: 20000, waitUntil: "commit" });
  const extra = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(extra).toBeLessThanOrEqual(2);
  await expect(page.getByRole("link", { name: /^Orders$/i }).first()).toBeVisible();
});
