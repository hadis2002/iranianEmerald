import { expect, test } from "@playwright/test"
import { readFileSync, readdirSync, statSync } from "node:fs"
import { join } from "node:path"

function files(root: string): string[] {
  return readdirSync(root).flatMap(name => {
    const path = join(root, name)
    return statSync(path).isDirectory() ? files(path) : [path]
  })
}

test("feedback system has no native dialogs or direct SweetAlert imports", async () => {
  const app = join(process.cwd(), "app")
  const source = files(app).filter(path => /\.(vue|ts)$/.test(path) && !path.endsWith("useAlert.ts"))
    .map(path => readFileSync(path, "utf8")).join("\n")
  expect(source).not.toMatch(/(?<![.\w])(alert|confirm|prompt)\s*\(/)
  expect(source).not.toMatch(/from\s+["']sweetalert2["']/)
})

test("all interface locales define shared alert copy", async () => {
  for (const locale of ["fa", "en", "ar", "tr"]) {
    const source = readFileSync(join(process.cwd(), "i18n", "locales", `${locale}.ts`), "utf8")
    for (const key of ["success", "error", "warning", "info", "confirm", "cancel", "loading", "genericError"]) {
      expect(source).toContain(`"${key}"`)
    }
  }
})
