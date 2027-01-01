import { expect, test } from "./browser";
import { samplePrompt, setupCommand } from "../app/components/example-data";

for (const mode of ["success", "denied", "missing", "legacy"] as const) {
  test("Copy command and prompt: " + mode, async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 800 });
    // Never read or overwrite the developer's system clipboard.
    await page.addInitScript(mode => {
      const record = (text: string) => { document.body.dataset.copied = text; };
      Object.defineProperty(navigator, "clipboard", {
        value: mode === "missing" || mode === "legacy" ? undefined : {
          async writeText(text: string) {
            if (mode === "denied") throw new DOMException("Denied", "NotAllowedError");
            record(text);
          },
        },
      });
      document.execCommand = command => {
        if (mode !== "legacy" || command !== "copy") return false;
        record((document.activeElement as HTMLTextAreaElement).value);
        return true;
      };
    }, mode);
    await page.goto("/docs/");
    for (const [label, selector, text] of [
      ["Copy command", "#add-the-server code[tabindex]", setupCommand],
      ["Copy prompt", "#check-a-claim p[tabindex]", samplePrompt],
    ]) {
      const target = page.locator(selector);
      const button = page.getByRole("button", { name: label });
      await expect(target).toHaveText(text);
      await button.click();
      if (mode === "success" || mode === "legacy") {
        await expect(page.locator("body")).toHaveAttribute("data-copied", text);
        await expect(target.locator("xpath=../..").getByRole("button", { name: "Copied" })).toBeVisible();
      } else {
        await expect(target).toBeFocused();
        expect(await page.evaluate(() => getSelection()?.toString())).toBe(text);
        await expect(button).toHaveAccessibleDescription(/copy it manually/);
        const help = page.locator("#" + await button.getAttribute("aria-describedby"));
        for (const width of [320, 390, 720]) {
          await page.setViewportSize({ width, height: 800 });
          expect(await help.evaluate(el => {
            const { left, right } = el.getBoundingClientRect();
            return left >= 0 && right <= innerWidth && el.scrollWidth <= el.clientWidth
              && document.documentElement.scrollWidth <= innerWidth;
          })).toBe(true);
        }
        await page.setViewportSize({ width: 320, height: 800 });
      }
    }
  });
}

test("Installer switches platform without changing the active command", async ({page}) => {
  await page.goto("/docs/");
  await page.getByRole("button", {name:"macOS / Linux"}).click();
  const block = page.locator("#add-the-server code[tabindex]");
  await expect(block).toContainText("python3.14 -m venv .venv");
  await expect(block).toContainText("$PWD/.venv/bin/python");
  await page.getByRole("button", {name:"Windows",exact:true}).click();
  await expect(block).toHaveText(setupCommand);
});
