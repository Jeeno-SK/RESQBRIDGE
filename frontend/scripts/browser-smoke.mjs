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
    await expect(page.getByRole("button", { name: "தமிழ்" })).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(page.locator("html")).toHaveAttribute("lang", "ta");
    await expect(page.getByRole("status")).toHaveText("தயார்");
    await page.keyboard.press("Enter");
    await expect(page.locator("html")).toHaveAttribute("lang", "en");
    assert.deepEqual(errors, []);
    console.log("PASS", engine.name(), browser.version(), "live API, keyboard and English/Tamil");
  } finally {
    await browser.close();
  }
}
