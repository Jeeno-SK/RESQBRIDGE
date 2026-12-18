import assert from "node:assert/strict";

import { chromium, expect, firefox } from "@playwright/test";

const baseURL = process.env.RESQ_BROWSER_URL ?? "https://127.0.0.1:5199";
if (!baseURL.startsWith("https://127.0.0.1:")) throw new Error("Use the isolated HTTPS loopback fixture.");
const { RESQ_M03_REPORTER: reporter, RESQ_M03_PASSWORD: password } = process.env;
if (!reporter || !password) throw new Error("Set the isolated synthetic reporter credentials.");

for (const engine of [chromium, firefox]) {
  const browser = await engine.launch();
  try {
    const page = await browser.newPage({ baseURL, ignoreHTTPSErrors: true });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto("/");
    await expect(page.getByRole("status")).toHaveText("Ready");
    await expect(page.getByText("Draft", { exact: true })).toBeVisible();
    await page.keyboard.press("Tab");
    await page.keyboard.press("Tab");
    await page.keyboard.press("Tab");
    await expect(page.getByRole("link", { name: "Go to account access" })).toBeFocused();
    await page.keyboard.press("Tab");
    const description = page.locator('textarea[name="description"]');
    await expect(description).toBeFocused();
    await page.keyboard.type("Synthetic witness report");
    await page.getByRole("button", { name: "தமிழ்" }).press("Enter");
    await expect(page.locator("html")).toHaveAttribute("lang", "ta");
    await expect(description).toHaveValue("Synthetic witness report");
    await page.getByRole("button", { name: "English" }).press("Enter");
    for (let index = 0; index < 4; index++) await page.keyboard.press("Tab");
    await expect(page.getByLabel("Estimated people affected")).toBeFocused();
    await page.keyboard.type("2");
    await page.keyboard.press("Tab");
    await expect(page.getByLabel("Location or uncertainty")).toBeFocused();
    await page.keyboard.type("Uncertain synthetic location");
    await page.keyboard.press("Tab");
    await expect(page.getByRole("button", { name: "Use device location" })).toBeFocused();
    for (let index = 0; index < 4; index++) await page.keyboard.press("Tab");
    await expect(page.getByLabel("Reported hazards")).toBeFocused();
    await page.keyboard.type("Witness observed synthetic debris");
    await page.keyboard.press("Tab");
    await expect(page.getByRole("button", { name: "Submit report", exact: true })).toBeFocused();
    const accepted = page.waitForResponse((response) =>
      response.url().endsWith("/api/v1/reports/") && response.request().method() === "POST");
    await page.keyboard.press("Enter");
    const response = await accepted;
    assert.equal(response.status(), 201);
    const original = await response.json();
    assert.equal(original.receipt_state, "server_received");
    assert.deepEqual(Object.keys(original).sort(), ["receipt_state", "report_id"]);
    await expect(page.getByText("Server received. No dispatch confirmed.")).toBeVisible();
    const check = page.waitForResponse((item) => item.url().endsWith("/receipt/access/"));
    await page.getByRole("button", { name: "Check receipt" }).click();
    assert.equal((await check).status(), 200);
    await page.getByLabel("Correction", { exact: true }).fill("Synthetic clarification");
    await page.getByRole("button", { name: "Append correction" }).click();
    await expect(page.getByText("Correction saved")).toBeVisible();
    await page.getByRole("button", { name: "Replace receipt proof" }).click();
    await expect(page.getByText("Receipt proof replaced")).toBeVisible();
    await page.getByLabel("Login", { exact: true }).fill(reporter);
    await page.getByLabel("Password", { exact: true }).fill(password);
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await expect(page.getByRole("button", { name: "Sign out" })).toBeEnabled();
    await page.getByRole("button", { name: "Witness reporting", exact: true }).click();
    const reset = page.getByRole("button", { name: "New report" });
    if (await reset.isVisible()) await reset.click();
    await description.fill("Synthetic report with attachment");
    await page.getByRole("button", { name: "Submit report", exact: true }).click();
    const file = page.getByLabel("Synthetic image (PNG or JPEG, up to 1 MiB)");
    await file.setInputFiles({
      name: "fixture.png",
      mimeType: "image/png",
      buffer: Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC", "base64"),
    });
    const uploaded = page.waitForResponse((item) => item.url().endsWith("/attachments/"));
    await page.getByRole("button", { name: "Attach image" }).click();
    const attachment = await uploaded;
    assert.equal(attachment.status(), 201);
    assert.deepEqual(Object.keys(await attachment.json()).sort(), ["created_at", "id"]);
    await expect(page.getByText("Image attached")).toBeVisible();
    assert.deepEqual(errors, []);
    console.log(`PASS M03 live ${engine.name()} ${browser.version()}: keyboard, language, receipt, correction, rotation, attachment`);
  } finally {
    await browser.close();
  }
}
