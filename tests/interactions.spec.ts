import type { Page } from "@playwright/test";
import { expect, test } from "./browser";

// Independent expectations from PRD §4 so the demo cannot pass by changing its own data.
const v1 = "https://arxiv.org/pdf/1906.08237v1#page=10";
const v2 = "https://arxiv.org/pdf/1906.08237v2#page=8";
const roberta = "https://arxiv.org/pdf/1907.11692v1#page=8";

async function checkVersion(page: Page, version: "v1" | "v2") {
  const demo = page.locator("#demo");
  const first = version === "v1";
  await expect(demo.getByRole("group").getByRole("button", { pressed: true })).toHaveText(version);
  const reply = demo.locator('[aria-live="polite"]').first();
  await expect(reply).toContainText(first ? "v1 · Table 4" : "v2 · Table 5");
  await expect(reply).toContainText(first ? "RoBERTa led by 0.4" : "XLNet ahead by 0.6");
  await expect(reply).toContainText(first ? "89.8" : "90.8");
  await expect(reply).toContainText("Training settings changed");
  await expect(demo.getByRole("link", { name: "Open XLNet source (" + version + ")" }))
    .toHaveAttribute("href", first ? v1 : v2);
  await expect(demo.getByRole("link", { name: /RoBERTa/ })).toHaveAttribute("href", roberta);
}

test("Desktop selection, source links and mobile score cards stay in sync", async ({ page }) => {
  await page.goto("/");
  const demo = page.locator("#demo");
  await expect(demo.getByText(/Historical replay/)).toBeVisible();
  await checkVersion(page, "v2");
  const rows = demo.locator("tbody tr");
  await rows.first().getByText("89.8").click();
  await checkVersion(page, "v1");
  await expect(rows.first().locator("td")).toHaveText(["v1 · Table 4(Selected)", "89.8", "90.2", "−0.4 pp"]);
  await rows.last().getByRole("button").press("Enter");
  await checkVersion(page, "v2");
  await expect(rows.last().locator("td")).toHaveText(["v2 · Table 5(Selected)", "90.8", "90.2", "+0.6 pp"]);
  const toggle = demo.getByRole("group");
  await toggle.getByText("v1").press("Space");
  await checkVersion(page, "v1");
  await page.keyboard.press("Tab");
  await expect(toggle.getByText("v2")).toBeFocused();
  await page.keyboard.press("Enter");
  await checkVersion(page, "v2");
  await page.setViewportSize({ width: 320, height: 780 });
  const card = demo.getByRole("button", { name: /v1 · Table 4/ });
  await card.click();
  await expect(card).toHaveAttribute("aria-pressed", "true");
  await expect(card).toContainText(/−0.4 pp.*89.8.*90.2/);
  await checkVersion(page, "v1");
});

test("Three-second replay, Stop and reduced motion", async ({ page }) => {
  await page.clock.install({ time: new Date("2026-12-31T00:00:00Z") });
  await page.goto("/");
  const motion = page.locator(".hero-landscape-drift");
  await page.getByRole("button", { name: "Pause background motion" }).click();
  await expect(motion).toHaveCSS("animation-play-state", "paused");
  await page.getByRole("button", { name: "Resume background motion" }).click();
  await expect(motion).toHaveCSS("animation-play-state", "running");
  await page.clock.pauseAt(new Date("2026-12-31T00:01:00Z"));
  const replay = page.getByRole("button", { name: /^Replay the/ });
  await replay.click();
  await page.clock.fastForward(2999);
  await checkVersion(page, "v1");
  await page.clock.fastForward(1);
  await checkVersion(page, "v2");
  await expect(page.locator("#demo [role=status]")).toContainText("Replay complete");
  await replay.click();
  await page.getByRole("button", { name: "Stop replay" }).press("Enter");
  await page.clock.fastForward(4000);
  await checkVersion(page, "v1");
  await expect(page.locator("#demo [role=status]")).toContainText("Replay stopped");
  await replay.click();
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(page.getByRole("button", { name: /background motion/ })).toHaveCount(0);
  await expect(motion).toHaveCSS("animation-name", "none");
  await page.clock.fastForward(4000);
  await checkVersion(page, "v1");
  await page.getByRole("button", { name: /Show version 2 without animation/ }).click();
  await checkVersion(page, "v2");
});

test("Docs links, setup, history and active sections", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/");
  await page.getByRole("link", { name: "Connect Clavre" }).click();
  await expect(page).toHaveURL("/docs/");
  await expect(page.getByRole("note", { name: "Local installation" })).toContainText("Hermes runs Clavre on your computer");
  await expect(page.locator("#check-a-claim")).toContainText("Historical replay");
  expect(await page.locator("#check-a-claim a").evaluateAll(links => links.map(a => a.getAttribute("href"))))
    .toEqual([v1, v2, roberta]);
  const left = page.getByRole("complementary", { name: "Documentation" });
  const right = page.getByRole("complementary", { name: "On this page" });
  await page.getByRole("link", { name: "Jump to setup" }).click();
  await expect(page).toHaveURL("/docs/#add-the-server");
  await expect(page.locator("#add-the-server code[tabindex]")).toBeInViewport();
  await expect(left.locator("[aria-current]")).toHaveText("Connect to Hermes");
  await right.getByText("Check a claim").click();
  await expect(page).toHaveURL("/docs/#check-a-claim");
  await expect(left.locator("[aria-current]")).toHaveText("First verification");
  await left.getByText("Review changes").click();
  await expect(page).toHaveURL("/docs/#review-changes");
  await expect(page.locator("#review-changes h2")).toBeInViewport();
  await page.goBack();
  await expect(page).toHaveURL("/docs/#check-a-claim");
  await expect(right.locator("[aria-current]")).toHaveText("Check a claim");
  await page.goto("/docs/#review-changes");
  await expect(page.locator("#review-changes h2")).toBeInViewport();
  // Wait for smooth scrolling to settle before Chrome saves the reload position.
  await page.evaluate(async () => {
    await document.fonts.ready;
    let last = -1, stable = 0;
    while (stable < 6) {
      await new Promise(resolve => requestAnimationFrame(resolve));
      stable = last === scrollY ? stable + 1 : 0;
      last = scrollY;
    }
  });
  await page.reload();
  await expect(page.locator("#review-changes h2")).toBeInViewport();
  await expect(right.locator("[aria-current]")).toHaveText("Review changes");
  await expect(left.locator("[aria-current]")).toHaveText("Review changes");
  await page.getByRole("navigation", { name: "Primary" }).getByText("Demo").click();
  await expect(page).toHaveURL("/#demo");
  await expect(page.locator("#demo h2")).toBeInViewport();
});

test("Mobile menus support keyboard, Escape, focus restoration and anchors", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  for (const [button, panel] of [["mobile-nav-panel", "How it works"], ["docs-menu-panel", "Connect to Hermes"]]) {
    const trigger = page.locator('[aria-controls="' + button + '"]');
    const menu = page.locator("#" + button);
    if (button === "docs-menu-panel") {
      await expect(page).toHaveURL("/docs/");
      await page.waitForLoadState("networkidle");
    }
    await trigger.press("Enter");
    await expect(menu.getByText(panel)).toBeFocused();
    await page.keyboard.press("Escape");
    await expect(menu).toBeHidden();
    await expect(trigger).toBeFocused();
    await trigger.click();
    await menu.getByText(button === "mobile-nav-panel" ? "Docs" : "Review changes", { exact: true }).click();
    await expect(menu).toBeHidden();
  }
  await expect(page).toHaveURL("/docs/#review-changes");
  await expect(page.locator("#review-changes h2")).toBeInViewport();
});
