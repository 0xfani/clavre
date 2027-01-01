import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  workers: 2,
  timeout: 60000,
  reporter: "list",
  use: { baseURL: "http://127.0.0.1:4317", channel: process.env.BROWSER_CHANNEL || "chrome" },
  globalSetup: "./preview.mjs",
});
