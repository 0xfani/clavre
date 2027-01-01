import { expect, test as base } from "@playwright/test";

// Keep browser tests offline, exercise the bundled fonts and catch failed
// prefetches even when they happen during a navigation or after a click.
export const test = base.extend({
  page: async ({ page, baseURL }, use) => {
    const errors: string[] = [];
    const local = (url: string) => new URL(url).origin === baseURL;
    await page.route("https://**.fontshare.com/**", route => route.abort());
    page.on("pageerror", error => errors.push(error.message));
    page.on("response", response => {
      if (local(response.url()) && response.status() >= 400) {
        errors.push(response.status() + " " + response.url());
      }
    });
    page.on("requestfailed", request => {
      const reason = request.failure()?.errorText;
      if (local(request.url()) && reason !== "net::ERR_ABORTED") {
        errors.push(reason + " " + request.url());
      }
    });
    await use(page);
    expect(errors).toEqual([]);
  },
});

export { expect };
