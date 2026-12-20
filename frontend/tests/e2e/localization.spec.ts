import { expect, test } from "@playwright/test";
import ar from "../../i18n/locales/ar";
import en from "../../i18n/locales/en";
import fa from "../../i18n/locales/fa";
import tr from "../../i18n/locales/tr";

function leafKeys(obj: Record<string, unknown>, prefix = ""): string[] {
  return Object.entries(obj).flatMap(([key, value]) => {
    const path = prefix ? `${prefix}.${key}` : key;
    if (value && typeof value === "object" && !Array.isArray(value)) {
      return leafKeys(value as Record<string, unknown>, path);
    }
    return [path];
  });
}

test("four locale files share the same keys", () => {
  const expected = leafKeys(en as unknown as Record<string, unknown>).sort();
  expect(leafKeys(fa as unknown as Record<string, unknown>).sort()).toEqual(expected);
  expect(leafKeys(ar as unknown as Record<string, unknown>).sort()).toEqual(expected);
  expect(leafKeys(tr as unknown as Record<string, unknown>).sort()).toEqual(expected);
});

test("persian default is rtl before any cookie is set", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(page.locator("html")).toHaveAttribute("lang", "fa");
  await expect(page.getByRole("link", { name: "پیگیری سفارش" }).first()).toBeVisible();
});

test("switching languages updates chrome and direction", async ({ page }) => {
  await page.goto("/en");
  await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
  await expect(page.getByRole("link", { name: "Track order" }).first()).toBeVisible();
  await page.goto("/ar");
  await expect(page.locator("html")).toHaveAttribute("dir", "rtl");
  await expect(page.locator("html")).toHaveAttribute("lang", "ar");
  await expect(page.getByRole("link", { name: "تتبع الطلب" }).first()).toBeVisible();
  await page.goto("/tr");
  await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
  await expect(page.locator("html")).toHaveAttribute("lang", "tr");
  await expect(page.getByRole("link", { name: "Sipariş takip" }).first()).toBeVisible();
  await page.goto("/en");
  await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
  await page.locator(".preferences-menu .utility-button").click()
  await page.locator(".language-list button").first().click()
  await expect(page.locator("html")).toHaveAttribute("lang", "fa");
  await expect(page).toHaveURL((url) => new URL(url).pathname === "/");
});

test("product packaging labels follow locale", async ({ page }) => {
  await page.goto("/en/product");
  await expect(page.getByRole("radiogroup", {name:/Packaging/i})).toContainText("Gift");
  await page.goto("/ar/product");
  await expect(page.locator("html")).toHaveAttribute("lang", "ar");
});

test("cart line uses translated packaging, not the raw code", async ({ page }) => {
  await page.goto("/en/product");
  await expect(page.getByRole("heading", { level: 1, name: /Baklava/i })).toBeVisible();
  await page.locator(".product-packages").getByText("Gift", {exact:true}).click();
  await page.getByTestId("add-to-cart").click();
  await expect(page).toHaveURL(/cart/, { timeout: 15000 });
  await expect(page.locator("main")).toContainText("Gift");
});
