import assert from "node:assert/strict";
import { chromium, expect, firefox } from "@playwright/test";

const { RESQ_BROWSER_URL: baseURL, RESQ_M08_DISPATCHER: dispatcher,
  RESQ_M08_REPORTER: reporter, RESQ_M08_PASSWORD: password } = process.env;
assert.ok(baseURL?.startsWith("https://127.0.0.1:") && dispatcher && reporter && password);

async function login(page, actor) {
  await page.goto("/");
  await page.getByLabel("Login", { exact: true }).fill(actor);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("button", { name: "Sign out", exact: true })).toBeVisible();
}

async function createIncident(page) {
  return page.evaluate(async () => {
    const { csrf_token } = await (await fetch("/api/v1/auth/csrf/")).json();
    const response = await fetch("/api/v1/incidents/", {
      method: "POST", headers: { "Content-Type": "application/json", "X-CSRFToken": csrf_token }, body: "{}",
    });
    if (!response.ok) throw new Error(`Incident fixture status ${response.status}`);
    return (await response.json()).id;
  });
}

for (const engine of [chromium, firefox]) {
  const browser = await engine.launch();
  try {
    const page = await browser.newPage({ baseURL, ignoreHTTPSErrors: true, viewport: { width: 768, height: 900 } });
    await login(page, dispatcher);
    const incident = await createIncident(page);
    await page.goto(`/?dispatch=${incident}`);
    const hazards = page.getByRole("region", { name: "Scene hazards" });
    await expect(hazards.getByText("No hazard observations recorded.")).toBeVisible();
    const observedAt = "2026-12-18T08:45";
    const source = "Synthetic observer A";
    const firstText = "Synthetic debris reported";
    const secondText = "Synthetic debris disputed by a second observer";
    const correctionText = "Synthetic correction with additional context";

    async function input(statement, origin) {
      await hazards.getByLabel("Observation time").fill(observedAt);
      await hazards.getByLabel("Evidence source").fill(origin);
      await hazards.getByLabel("Hazard statement").fill(statement);
    }

    await input(firstText, source);
    await hazards.getByRole("button", { name: "Record observation", exact: true }).click();
    const first = hazards.getByRole("listitem").filter({ hasText: firstText });
    await expect(first.getByText("Reported", { exact: true })).toBeVisible();
    const originalTime = await first.locator("time").getAttribute("datetime");
    await input(secondText, "Synthetic observer B");
    await hazards.getByRole("button", { name: "Record observation", exact: true }).click();
    const second = hazards.getByRole("listitem").filter({ hasText: secondText });
    await expect(second.getByText("Reported", { exact: true })).toBeVisible();
    await first.getByRole("button", { name: "Mark reviewed", exact: true }).click();
    await expect(first.getByText("Reviewed", { exact: true })).toBeVisible();
    await expect(first.locator("time")).toHaveAttribute("datetime", originalTime);
    await expect(first.getByText(source)).toBeVisible();
    await expect(second.getByText("Reported", { exact: true })).toBeVisible();
    await second.getByRole("button", { name: "Mark disputed", exact: true }).click();
    await expect(second.getByText("Disputed", { exact: true })).toBeVisible();

    await first.getByRole("button", { name: "Add correction", exact: true }).click();
    await input(correctionText, "Synthetic observer A follow-up");
    await hazards.locator("form").getByRole("button", { name: "Add correction", exact: true }).click();
    const correction = hazards.getByRole("listitem").filter({ hasText: correctionText });
    const firstId = await first.getAttribute("id");
    await expect(correction.locator(`a[href="#${firstId}"]`)).toBeVisible();
    await page.reload();
    await expect(correction).toBeVisible();
    await expect(first.getByText("Reviewed", { exact: true })).toBeVisible();

    const restricted = await browser.newPage({ baseURL, ignoreHTTPSErrors: true });
    await login(restricted, reporter);
    assert.equal(await restricted.evaluate(async () => (await fetch("/api/v1/hazard-observations/")).status), 403);
    await restricted.goto(`/?dispatch=${incident}`);
    await expect(restricted.getByText(firstText, { exact: true })).toHaveCount(0);
    console.log(`PASS M08 HTTPS ${engine.name()} ${browser.version()}: conflicts, provenance, review, correction, reload and dispatcher isolation`);
  } finally {
    await browser.close();
  }
}
