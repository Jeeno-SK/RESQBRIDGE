import assert from "node:assert/strict";
import { chromium, expect, firefox } from "@playwright/test";

const url = process.env.RESQ_BROWSER_URL ?? "http://127.0.0.1:5173";
for (const engine of [chromium, firefox]) {
  const browser = await engine.launch();
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(url);
    await expect(page.getByRole("status")).toHaveText("Ready");
    await page.keyboard.press("Tab");
    const language = page.getByRole("button", { name: "தமிழ்" });
    await expect(language).toBeFocused();
    assert.equal(await language.evaluate((node) => getComputedStyle(node).outlineStyle), "solid");
    await page.keyboard.press("Enter");
    await expect(page.locator("html")).toHaveAttribute("lang", "ta");
    await expect(page.getByRole("status")).toHaveText("தயார்");
    await page.setViewportSize({ width: 360, height: 900 });
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
    await page.keyboard.press("Enter");
    await expect(page.locator("html")).toHaveAttribute("lang", "en");
    for (const width of [360, 768, 1440]) {
      await page.setViewportSize({ width, height: 900 });
      await expect(page.getByRole("heading", { name: "Witness report" })).toBeVisible();
      await expect(page.getByRole("heading", { name: "Account access" })).toBeVisible();
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1),
        `Page overflows a ${width}px viewport`);
    }
    assert.deepEqual(errors, []);
    console.log("PASS", engine.name(), browser.version(), "live API, keyboard, English/Tamil and 360/768/1440px layouts");
  } finally {
    await browser.close();
  }
}
