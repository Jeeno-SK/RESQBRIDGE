import assert from "node:assert/strict";
import { randomBytes, randomUUID } from "node:crypto";
import { chromium, expect, firefox } from "@playwright/test";

const baseURL = process.env.RESQ_BROWSER_URL ?? "https://127.0.0.1:5207";
if (!baseURL.startsWith("https://127.0.0.1:")) throw new Error("Use isolated HTTPS loopback.");
const { RESQ_M07_REVIEWER: reviewer, RESQ_M07_PASSWORD: password } = process.env;
if (!reviewer || !password) throw new Error("Set the isolated dispatcher credentials.");

async function send(page, endpoint, body, { proof, version, method = "POST" } = {}) {
  return page.evaluate(async ({ endpoint, body, proof, version, method }) => {
    const token = await (await fetch("/api/v1/auth/csrf/")).json();
    const headers = { "Content-Type": "application/json", "X-CSRFToken": token.csrf_token };
    if (proof) headers["X-Receipt-Proof"] = proof;
    if (version !== undefined) headers["If-Match"] = '"' + version + '"';
    const response = await fetch(endpoint, { method, headers, body: JSON.stringify(body) });
    return { status: response.status, body: await response.json() };
  }, { endpoint, body, proof, version, method });
}

for (const engine of [chromium, firefox]) {
  const browser = await engine.launch();
  try {
    const page = await browser.newPage({ baseURL, ignoreHTTPSErrors: true });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto("/");
    await expect(page.getByRole("status")).toHaveText("Ready");

    // Unique synthetic time windows let both browsers share the disposable database.
    const when = new Date(Date.UTC(2026, 0, 1) + randomBytes(4).readUInt32BE() * 1000).toISOString();
    async function witness(point, location_note, hazards) {
      const result = await send(page, "/api/v1/reports/", {
        client_uuid: randomUUID(), language: "en", description: "Synthetic witness",
        source: "manual", accuracy_m: 8, observed_at: when, point, location_note, hazards,
      }, { proof: randomBytes(32).toString("base64url") });
      assert.equal(result.status, 201);
      return result.body.report_id;
    }
    const seed = await witness([80, 13], "Synthetic road A", "Debris reported");
    const neighbour = await witness([80.001, 13], "Synthetic road B", "Smoke reported");
    await page.getByLabel("Login", { exact: true }).fill(reviewer);
    await page.getByLabel("Password", { exact: true }).fill(password);
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await page.getByRole("button", { name: "Incident review", exact: true }).click();
    const panel = page.getByRole("region", { name: "Incident reconciliation" });
    await expect(panel).toBeVisible();
    const observed = await send(page, "/api/v1/location-observations/", { source: "report", report_id: seed });
    assert.equal(observed.status, 201);
    const resolution = await send(page, "/api/v1/location-observations/" + observed.body.id + "/resolutions/", {
      point: [80, 13], accuracy_m: 8, rationale: "Synthetic location review",
    });
    assert.equal(resolution.status, 201);
    await panel.getByLabel("Reviewed location ID", { exact: true }).fill(resolution.body.id);
    await panel.getByRole("button", { name: "Create incident" }).click();
    await expect(panel.getByText("Conflicts · Road or location note, Reported hazards, Coordinates")).toBeVisible();
    await expect(panel.getByText("Candidate window · 250 m / 1800 s", { exact: true })).toBeVisible();
    await expect(panel.getByRole("button", { name: "Accept match" })).toHaveCount(0);
    const incidentId = await panel.getByLabel("Incident ID", { exact: true }).inputValue();
    await panel.getByLabel("Next state").selectOption("under_review");
    await panel.getByRole("button", { name: "Change state" }).click();
    await expect(panel.getByText("Dispatcher transitioned incident to under_review", { exact: false })).toBeVisible();

    async function link(report, reason) {
      await panel.getByLabel("Link report ID").fill(report);
      await panel.getByLabel("Link reason", { exact: true }).fill(reason);
      await panel.getByRole("button", { name: "Link report", exact: true }).click();
      await expect(panel.getByText(reason, { exact: false })).toBeVisible();
    }
    await link(seed, "Keep original anchor");
    const suggestion = panel.locator("li").filter({ hasText: neighbour }).filter({ hasText: "Human review required" });
    await suggestion.getByRole("button", { name: "Use report for link" }).click();
    await expect(panel.getByLabel("Link report ID")).toHaveValue(neighbour);
    await link(neighbour, "Compare conflicting road reports");
    await suggestion.getByRole("button", { name: "Accept match" }).click();
    await expect(panel.getByRole("heading", { name: "Match review history" })).toBeVisible();
    const associated = panel.locator("li").filter({ hasText: neighbour }).filter({ hasText: "Original location" });
    await associated.getByLabel("Unlink reason").fill("Conflicting road verified separately");
    await associated.getByRole("button", { name: "Unlink", exact: true }).click();
    await expect(associated.getByText("Unlinked", { exact: true })).toBeVisible();

    await page.reload();
    await page.getByRole("button", { name: "Incident review", exact: true }).click();
    await expect(panel).toBeVisible();
    await panel.getByLabel("Incident ID", { exact: true }).fill(incidentId);
    await panel.getByRole("button", { name: "Open incident" }).click();
    await expect(panel.getByText("Conflicting road verified separately", { exact: false })).toBeVisible();
    await expect(panel.getByText("Road or location note · Synthetic road A")).toBeVisible();
    await expect(panel.getByText("Road or location note · Synthetic road B")).toBeVisible();
    await panel.getByLabel("Next state").selectOption("verified");
    await panel.getByRole("button", { name: "Change state" }).click();
    await expect(panel.getByText("Dispatcher transitioned incident to verified", { exact: false })).toBeVisible();
    await panel.getByLabel("Next state").selectOption("resolved");
    await panel.getByRole("button", { name: "Change state" }).click();
    await expect(panel.getByText("Closure requires a verified assignment check.")).toBeVisible();
    const latest = await page.request.get("/api/v1/incidents/" + incidentId + "/");
    const closed = await send(page, "/api/v1/incidents/" + incidentId + "/", { state: "closed" }, {
      method: "PATCH", version: (await latest.json()).version,
    });
    if (process.env.RESQ_VERIFY_M13 === "1") {
      assert.equal(closed.status, 200);
      assert.equal(closed.body.state, "closed");
    } else {
      assert.equal(closed.status, 409);
      assert.equal(closed.body.code, "assignment_check_unavailable");
    }
    if (process.env.RESQ_VERIFY_M12 === "1") {
      await page.getByRole("button", { name: "Dispatch", exact: true }).click();
      const dashboard = page.getByRole("region", { name: "Dispatcher command center" });
      const search = dashboard.getByLabel("Incident ID", { exact: true });
      const apply = dashboard.getByRole("button", { name: "Apply", exact: true });
      await search.fill(randomUUID());
      await apply.click();
      await expect(dashboard.getByText("No matching incidents.")).toBeVisible();
      await page.route("**/api/v1/dispatch/queue/**", (route) => route.abort(), { times: 1 });
      await dashboard.getByRole("button", { name: "Refresh", exact: true }).click();
      await expect(dashboard.getByRole("alert")).toHaveText("The request failed. Check the connection and retry.");
      await search.fill(incidentId);
      await apply.click();
      await dashboard.getByRole("navigation", { name: "Incident queue" }).getByRole("button", { name: new RegExp(incidentId) }).click();
      await expect(dashboard.getByRole("heading", { name: "Unified Incident Record" })).toBeVisible();
      await expect(dashboard.getByText("Synthetic road B", { exact: true })).toBeVisible();
      const anchor = dashboard.getByText("Synthetic road A", { exact: true }).locator("..");
      await anchor.getByRole("button", { name: "Review report location" }).click();
      await expect(page.getByLabel("Report ID", { exact: true })).toHaveValue(seed);
      await page.getByRole("button", { name: "Dispatch", exact: true }).click();
      await expect(dashboard.getByRole("checkbox", { name: /Reviewed/ })).toBeChecked();
      await dashboard.getByRole("checkbox", { name: /Reviewed/ }).uncheck();
      await expect(dashboard.locator(".dispatch-marker")).toHaveCount(2);
      await dashboard.getByLabel("Decision", { exact: true }).fill("Compare synthetic routes");
      await dashboard.getByLabel("Rationale", { exact: true }).fill("Preserve both reported observations.");
      let attemptedOperation;
      await page.route("**/decisions/", async (route) => {
        attemptedOperation = route.request().postDataJSON().operation_id;
        await route.fulfill({ status: 503, json: { code: "synthetic_unavailable" } });
      }, { times: 1 });
      await dashboard.getByRole("button", { name: "Record simulated decision" }).click();
      await expect(dashboard.getByRole("alert")).toHaveText("The request failed. Check the connection and retry.");
      await expect(dashboard.getByText("No decisions recorded.")).toBeVisible();
      const saved = page.waitForResponse((response) => response.url().endsWith("/decisions/") && response.request().method() === "POST", { timeout: 5000 });
      await dashboard.getByRole("button", { name: "Record simulated decision" }).click();
      const response = await saved.catch((error) => { throw new Error(`Decision request missing. Browser errors: ${errors.join(", ")}`, { cause: error }); });
      assert.equal(response.status(), 201, JSON.stringify(await response.json()));
      assert.equal(response.request().postDataJSON().operation_id, attemptedOperation);
      await expect(dashboard.getByText(/Preserve both reported observations/)).toBeVisible();
      await page.reload();
      await expect(dashboard.getByRole("checkbox", { name: /Reviewed/ })).toBeChecked();
      await expect(dashboard.getByText(/Preserve both reported observations/)).toBeVisible();
      for (const width of [360, 768, 1440]) {
        await page.setViewportSize({ width, height: 844 });
        await expect(dashboard.getByRole("navigation", { name: "Incident queue" })).toBeVisible();
        assert.ok(await dashboard.evaluate((node) => node.scrollWidth <= node.clientWidth + 1),
          `Dispatcher workspace overflows a ${width}px viewport`);
      }
      const timeline = await page.request.get(`/api/v1/incidents/${incidentId}/timeline/`);
      const result = await timeline.json();
      assert.equal(result.decisions[0].decision, "Compare synthetic routes");
      assert.equal(result.decisions[0].simulated, true);
      assert.ok(result.decisions[0].actor_id);
      console.log("PASS M12", engine.name(), browser.version(), "queue, evidence layers, simulated decision, actor and reload");
    }
    assert.deepEqual(errors, []);
    console.log("PASS M07", engine.name(), browser.version(), "review, conflict, explicit link, unlink, reload and closure");
  } finally {
    await browser.close();
  }
}
