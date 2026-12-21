import { test, expect } from "@playwright/test"
import { signInCustomer } from "./helpers/auth"

test.skip(process.env.SALES_SANDBOX !== "1", "Requires disposable authenticated sales fixtures")

for (const lang of ["fa","en","ar","tr"]) {
  const prefix = lang === "fa" ? "" : "/" + lang
  test("business profile and receiving controls in " + lang, async ({ page }) => {
    await signInCustomer(page)
    await page.goto(prefix + "/account")
    const details = page.locator("details").filter({has:page.locator('select[name="entity"]')})
    await details.locator("summary").click()
    const entity = details.locator('[name="entity"]')
    const activity = details.locator('[name="activity"]')
    const company = details.locator('input[placeholder]')
    const original = [await entity.inputValue(),await activity.inputValue(),await company.inputValue()]
    await entity.selectOption("company")
    await activity.selectOption("restaurant")
    await company.fill("")
    await expect.poll(() => company.evaluate((el:HTMLInputElement) => el.validity.valueMissing)).toBe(true)
    const save = async () => {
      const result = page.waitForResponse(r => r.url().endsWith("/account/business") && r.request().method()==="PUT")
      await details.locator("form button").click()
      expect((await result).status()).toBe(200)
    }
    await company.fill("QA")
    await save()
    await page.reload()
    await details.locator("summary").click()
    await expect(entity).toHaveValue("company")
    await expect(activity).toHaveValue("restaurant")
    await entity.selectOption(original[0])
    await activity.selectOption(original[1])
    await company.fill(original[2])
    await save()
    await page.context().clearCookies()
    await page.evaluate(() => localStorage.removeItem("damghan-access"))
    await signInCustomer(page,"admin@damghan.com","AdminPass123!")
    await page.goto(prefix + "/admin/settings")
    const publication = page.getByTestId("publication-settings")
    await publication.locator("summary").click()
    await expect(publication.locator("select")).toHaveValue(lang)
    const heading = publication.locator("[name=invoice-heading]")
    await heading.fill("Version A")
    await publication.locator("select").selectOption(lang === "en" ? "fa" : "en")
    await expect(heading).not.toHaveValue("Version A")
    await publication.locator("select").selectOption(lang)
    await expect(heading).toHaveValue("Version A")
    await publication.locator("summary").click()
    const editor = page.locator("details").filter({has:page.locator("form input[name=card_number]")})
    await page.getByTestId("receiving-settings").locator("summary").click()
    await expect(editor.locator("input[name=card_number]")).toBeVisible()
    await expect(editor.locator("button")).toBeDisabled()
    await editor.locator("input[name=address]").fill("sandbox")
    await expect(editor.locator("button")).toBeDisabled()
  })
}

test("a late province response cannot replace the selected country", async ({ page }) => {
  await signInCustomer(page)
  let release!: () => void
  const gate = new Promise<void>(resolve => { release = resolve })
  const iran = page.waitForRequest(r => r.url().includes("/locations/provinces?") && new URL(r.url()).searchParams.get("country") === "IR")
  await page.route("**/locations/provinces?**", async route => {
    if (new URL(route.request().url()).searchParams.get("country") === "IR") await gate
    await route.continue()
  })
  try {
    await page.goto("/en/wholesale/request", {waitUntil:"domcontentloaded"})
    await iran
    await page.getByPlaceholder('Phone').fill('09120000000')
    await page.getByTestId('request-next').click()
    await page.getByTestId("loc-country").selectOption("TR")
    const province = page.getByTestId("loc-province")
    await province.selectOption("istanbul")
    const late = page.waitForResponse(r => r.url().includes("/locations/provinces?") && new URL(r.url()).searchParams.get("country") === "IR")
    release()
    await (await late).finished()
    await page.getByTestId("loc-city").selectOption({index:1})
    await expect(province).toHaveValue("istanbul")
    await expect(province.locator('option[value="tehran"]')).toHaveCount(0)
  } finally { release() }
})
