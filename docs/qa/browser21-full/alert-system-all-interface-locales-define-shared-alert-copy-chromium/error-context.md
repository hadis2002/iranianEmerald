# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: alert-system.spec.ts >> all interface locales define shared alert copy
- Location: frontend\tests\e2e\alert-system.spec.ts:20:1

# Error details

```
Error: ENOENT: no such file or directory, open 'C:\Users\lohesama\Desktop\iranian\iranianEmerald\i18n\locales\fa.ts'
```

# Test source

```ts
  1  | import { expect, test } from "@playwright/test"
  2  | import { readFileSync, readdirSync, statSync } from "node:fs"
  3  | import { join } from "node:path"
  4  | 
  5  | function files(root: string): string[] {
  6  |   return readdirSync(root).flatMap(name => {
  7  |     const path = join(root, name)
  8  |     return statSync(path).isDirectory() ? files(path) : [path]
  9  |   })
  10 | }
  11 | 
  12 | test("feedback system has no native dialogs or direct SweetAlert imports", async () => {
  13 |   const app = join(process.cwd(), "app")
  14 |   const source = files(app).filter(path => /\.(vue|ts)$/.test(path) && !path.endsWith("useAlert.ts"))
  15 |     .map(path => readFileSync(path, "utf8")).join("\n")
  16 |   expect(source).not.toMatch(/(?<![.\w])(alert|confirm|prompt)\s*\(/)
  17 |   expect(source).not.toMatch(/from\s+["']sweetalert2["']/)
  18 | })
  19 | 
  20 | test("all interface locales define shared alert copy", async () => {
  21 |   for (const locale of ["fa", "en", "ar", "tr"]) {
> 22 |     const source = readFileSync(join(process.cwd(), "i18n", "locales", `${locale}.ts`), "utf8")
     |                    ^ Error: ENOENT: no such file or directory, open 'C:\Users\lohesama\Desktop\iranian\iranianEmerald\i18n\locales\fa.ts'
  23 |     for (const key of ["success", "error", "warning", "info", "confirm", "cancel", "loading", "genericError"]) {
  24 |       expect(source).toContain(`"${key}"`)
  25 |     }
  26 |   }
  27 | })
  28 | 
```