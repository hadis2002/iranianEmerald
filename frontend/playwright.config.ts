import { defineConfig, devices } from "@playwright/test";

const baseURL = process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000";

export default defineConfig({
  testDir: "./tests/e2e",
  timeout: 60000,
  workers: 1,
  use: {
    baseURL,
    trace: "on-first-retry",
    launchOptions: {args: process.env.PLAYWRIGHT_LOCAL_CERT_PIN ? ['--ignore-certificate-errors-spki-list='+process.env.PLAYWRIGHT_LOCAL_CERT_PIN] : []},
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"], channel: "chrome" } }],
  webServer: process.env.PLAYWRIGHT_BASE_URL
    ? undefined
    : {
        command: "npm run dev:e2e",
        url: "http://localhost:3000/en/login",
        reuseExistingServer: !process.env.CI,
        timeout: 180000,
      },
});
