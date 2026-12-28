import { defineConfig } from "@playwright/test";
const baseURL = "http://127.0.0.1:3142";
export default defineConfig({
  testDir: "tests",
  workers: 1,
  use: {
    baseURL,
    launchOptions: { executablePath: process.env.CHROMIUM_PATH },
  },
  webServer: {
    command:
      process.env.STRUCTURA_STATIC === "1"
        ? "python3 -m http.server 3142 --bind 127.0.0.1 --directory out"
        : "npm start -- -p 3142",
    url: baseURL,
    reuseExistingServer:
      process.env.STRUCTURA_STATIC !== "1" && !!process.env.REUSE_STUDIO,
  },
  projects: [
    { name: "desktop", use: { viewport: { width: 1366, height: 920 } } },
    {
      name: "mobile",
      use: {
        viewport: { width: 390, height: 844 },
        hasTouch: true,
        isMobile: true,
      },
    },
  ],
});
