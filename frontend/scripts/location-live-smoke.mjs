import assert from "node:assert/strict";
import { chromium, expect, firefox } from "@playwright/test";

const baseURL = process.env.RESQ_BROWSER_URL ?? "https://127.0.0.1:5199";
if (!baseURL.startsWith("https://127.0.0.1:")) throw new Error("Use the isolated HTTPS loopback fixture.");
const { RESQ_M04_REVIEWER: reviewer, RESQ_M04_PASSWORD: password } = process.env;
if (!reviewer || !password) throw new Error("Set the synthetic dispatcher credentials.");

async function submit(page, source) {
  await page.getByLabel("What did you observe?").fill("Synthetic location evidence");
  const sent = page.waitForResponse((response) => response.url().endsWith("/reports/") && response.request().method() === "POST");
  await page.getByRole("button", { name: "Submit report", exact: true }).press("Enter");
  const response = await sent;
  assert.equal(response.status(), 201);
  const submitted = response.request().postDataJSON();
  assert.equal(submitted.source, source);
  return { submitted, id: (await response.json()).report_id };
}

for (const engine of [chromium, firefox]) {
  const browser = await engine.launch();
  try {
    const options = { baseURL, ignoreHTTPSErrors: true };
    const context = await browser.newContext(options);
    await context.grantPermissions(["geolocation"]);
    await context.setGeolocation({ longitude: 80.27, latitude: 13.08, accuracy: 12.25 });
    const page = await context.newPage();
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto("/");
    await expect(page.getByRole("status")).toHaveText("Ready");
    await page.getByRole("button", { name: "Use device location" }).click();
    await expect(page.getByLabel("Accuracy in metres")).toHaveValue("13");
    const device = await submit(page, "device");
    assert.deepEqual(device.submitted.point, [80.27, 13.08]);
    assert.ok(device.submitted.observed_at);

    const denied = await browser.newContext(options);
    await denied.addInitScript(() => {
      Object.defineProperty(navigator.geolocation, "getCurrentPosition", {
        value: (_success, reject) => reject({ code: 1, message: "Synthetic permission denial" }),
      });
    });
    const fallback = await denied.newPage();
    await fallback.goto("/");
    await fallback.getByRole("button", { name: "Use device location" }).click();
    await expect(fallback.getByText(/Device location unavailable/)).toBeVisible();
    await fallback.getByLabel("Reported longitude").fill("80.4");
    await fallback.getByLabel("Reported latitude").fill("13.4");
    const manual = await submit(fallback, "manual");
    assert.deepEqual(manual.submitted.point, [80.4, 13.4]);
    assert.equal(manual.submitted.accuracy_m, undefined);
    await fallback.getByRole("button", { name: "New report" }).click();
    await fallback.getByRole("button", { name: "Use device location" }).click();
    await expect(fallback.getByText(/Device location unavailable/)).toBeVisible();
    const incomplete = await submit(fallback, "unavailable");
    assert.equal(incomplete.submitted.point, undefined);
    await denied.close();

    await page.getByLabel("Login", { exact: true }).fill(reviewer);
    await page.getByLabel("Password", { exact: true }).fill(password);
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await page.getByRole("button", { name: "Location review", exact: true }).click();
    await expect(page.getByRole("heading", { name: "Location review" })).toBeVisible();
    await page.getByLabel("Report ID", { exact: true }).fill(device.id);
    await page.getByRole("button", { name: "Normalize report location" }).click();
    await expect(page.getByText("Device · 13 m", { exact: true })).toHaveCount(2);
    await expect(page.getByText(/Coordinate map/)).toBeVisible();
    await page.getByLabel("Longitude", { exact: true }).fill("80.29");
    await page.getByLabel("Latitude", { exact: true }).fill("13.09");
    await page.getByLabel("Accuracy (metres)", { exact: true }).fill("21.25");
    await page.getByLabel("Review rationale").fill("Synthetic reviewed position");
    const saved = page.waitForResponse((response) =>
      response.url().endsWith("/resolutions/") && response.request().method() === "POST");
    await page.getByRole("button", { name: "Save reviewed location" }).click();
    await expect(page.getByText("Revision 1 · Synthetic reviewed position")).toBeVisible();
    const resolution = await (await saved).json();
    await page.getByRole("button", { name: "Use reviewed location in an incident" }).click();
    await expect(page.getByLabel("Reviewed location ID", { exact: true })).toHaveValue(resolution.id);
    await page.reload();
    await page.getByRole("button", { name: "Location review", exact: true }).click();
    await expect(page.getByText("Revision 1 · Synthetic reviewed position")).toBeVisible();
    await expect(page.getByText("Manual · 21.25 m", { exact: true })).toBeVisible();
    await expect(page.getByText(device.id, { exact: true })).toBeVisible();
    await expect(page.getByText("80.27, 13.08", { exact: true })).toHaveCount(2);
    await expect(page.getByText("80.29, 13.09", { exact: true })).toBeVisible();
    await page.getByLabel("Report ID", { exact: true }).fill(incomplete.id);
    await page.getByRole("button", { name: "Normalize report location" }).click();
    await expect(page.getByText("No coordinates", { exact: true })).toHaveCount(2);
    await expect(page.getByText(/Coordinate map/)).toHaveCount(0);
    await page.getByRole("button", { name: "Sign out" }).click();
    await expect(page.getByRole("heading", { name: "Location review" })).toHaveCount(0);
    assert.deepEqual(errors, []);
    console.log("PASS M04", engine.name(), browser.version(), "GPS, denial, manual, incomplete, map and provenance reload");
  } finally {
    await browser.close();
  }
}
