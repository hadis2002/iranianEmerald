import { expect, test } from "@playwright/test";

const viewports = [
  { width: 360, height: 800 },
  { width: 390, height: 844 },
  { width: 412, height: 915 },
  { width: 768, height: 1024 },
];

const paths = [
  "/login",
  "/en/login",
  "/ar/login",
  "/en/register",
  "/register",
  "/forgot-password",
  "/en/forgot-password",
  "/en/reset-password?token=dev-placeholder",
  "/reset-password?token=dev-placeholder",
];

async function horizontalOverflow(page: import("@playwright/test").Page) {
  return page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
}

async function panelStyles(page: import("@playwright/test").Page) {
  return page.evaluate(() => {
    const el = document.querySelector(".auth-panel");
    if (!el) return null;
    const s = getComputedStyle(el);
    return {
      borderTopWidth: s.borderTopWidth,
      boxShadow: s.boxShadow,
      backgroundColor: s.backgroundColor,
    };
  });
}

for (const { width, height } of viewports) {
  for (const path of paths) {
    test(`auth mobile flat ${path} at ${width}x${height}`, async ({ page }) => {
      await page.setViewportSize({ width, height });
      await page.goto(path, { waitUntil: "domcontentloaded" });
      expect(await horizontalOverflow(page)).toBeLessThanOrEqual(2);
      const styles = await panelStyles(page);
      expect(styles).not.toBeNull();
      if (styles) {
        expect(styles.borderTopWidth).toBe("0px");
        expect(styles.boxShadow).toBe("none");
      }
    });
  }
}

test("auth desktop card at 1366x768", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto("/en/login", { waitUntil: "domcontentloaded" });
  const styles = await panelStyles(page);
  expect(styles).not.toBeNull();
  if (styles) {
    expect(styles.borderTopWidth).not.toBe("0px");
  }
});
