import { expect, test } from "@playwright/test";

const viewports = [
  { width: 1920, height: 1080 },
  { width: 1366, height: 768 },
  { width: 1024, height: 768 },
  { width: 768, height: 1024 },
  { width: 390, height: 844 },
  { width: 360, height: 800 },
];

const paths = ["/login", "/en/login", "/ar/login", "/tr/login"];

async function horizontalOverflow(page: import("@playwright/test").Page) {
  return page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
}

for (const { width, height } of viewports) {
  for (const path of paths) {
    test(`login layout ${path} at ${width}x${height}`, async ({ page }) => {
      await page.setViewportSize({ width, height });
      await page.goto(path, { waitUntil: "domcontentloaded" });
      expect(await horizontalOverflow(page)).toBeLessThanOrEqual(2);
      await expect(page.getByTestId("google-sign-in")).toBeVisible();
      await expect(page.locator("input[name=email]")).toBeVisible();
      const card = page.locator(".login-page__card");
      await expect(card).toBeVisible();
      const box = await card.boundingBox();
      expect(box).not.toBeNull();
      if (box) {
        expect(box.width).toBeLessThanOrEqual(width);
        expect(box.x).toBeGreaterThanOrEqual(-1);
        expect(box.x + box.width).toBeLessThanOrEqual(width + 1);
      }
    });
  }
}
