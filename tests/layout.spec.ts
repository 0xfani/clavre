import { expect, test } from "./browser";

for (const route of ["/", "/docs/"]) {
  test("Layout and navigation " + route, async ({ page }, info) => {
    await page.goto(route);
    await page.evaluate(() => document.fonts.ready);
    await expect(page.locator("h1")).toBeVisible();
    const name = route === "/" ? "landing" : "docs";
    for (const width of [1440, 390, 320, 768, 1024, 1200, 1280, 1366, 640, 720]) {
      const height = width === 1366 ? 768 : width === 720 ? 450 : 900;
      await page.setViewportSize({ width, height });
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      const data = await page.evaluate(() => {
        const first = (selector: string) => document.querySelector(selector)?.getBoundingClientRect();
        return {
          overflow: document.documentElement.scrollWidth - innerWidth,
          heading: first("h1")?.height,
          demo: first("#demo")?.top,
          setup: document.querySelector("#add-the-server code[tabindex]")?.closest(".bg-terminal")?.getBoundingClientRect().bottom,
          links: [...document.links].filter(link => link.hash && link.origin === location.origin && link.pathname === location.pathname && !document.getElementById(link.hash.substring(1))).map(a=>a.href)
        };
      });
      if ([1440,390,320].includes(width)) {
        console.log(name, width, data);
        await page.screenshot({fullPage:true, animations:"disabled",path:info.outputPath(name + "-" + width + ".png")});
      }
      expect.soft(data.overflow, name + " " + width).toBeLessThanOrEqual(0);
      expect.soft(data.links).toEqual([]);
      if (route === "/docs/" && width === 1440) {
        await expect(page.getByRole("button", { name: "Copy command" })).toBeInViewport();
      }
      if (width === 1440 && !process.env.NEXT_PUBLIC_CLAVRE_REPO) {
        await expect(page.locator("header").getByText("GitHub soon").first()).toBeVisible();
      }
    }
  });
}
