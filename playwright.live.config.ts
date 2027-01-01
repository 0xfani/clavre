import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests",
  workers: 2,
  timeout: 60000,
  reporter: "list",
  use: { baseURL: "https://clavre.xyz", channel: process.env.BROWSER_CHANNEL || "chrome" },
  
});

