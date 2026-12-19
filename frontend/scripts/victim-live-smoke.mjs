import assert from "node:assert/strict";
import { randomBytes, randomUUID } from "node:crypto";
import { chromium, expect, firefox } from "@playwright/test";

const { RESQ_BROWSER_URL: baseURL, RESQ_M13_SENDER: dispatcher, RESQ_M13_RESPONDER: responder,
  RESQ_M13_MEMBERSHIP: membership, RESQ_M13_PASSWORD: password } = process.env;
assert.ok(baseURL?.startsWith("https://127.0.0.1:") && dispatcher && responder && membership && password);

async function login(page, actor) {
  await page.goto("/");
  await page.getByLabel("Login", { exact: true }).fill(actor);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("button", { name: "Sign out", exact: true })).toBeVisible();
}

async function write(page, path, body, options = {}) {
  const result = await page.evaluate(async ({ path, body, options }) => {
    const csrf = await (await fetch("/api/v1/auth/csrf/")).json();
    const headers = { "Content-Type": "application/json", "X-CSRFToken": csrf.csrf_token };
    if (options.proof) headers["X-Receipt-Proof"] = options.proof;
    if (options.version) headers["If-Match"] = `"${options.version}"`;
    const response = await fetch(path, { method: options.method ?? "POST", headers, body: JSON.stringify(body) });
    return { status: response.status, body: await response.json() };
  }, { path, body, options });
  assert.equal(result.status, options.status ?? (options.method === "PATCH" ? 200 : 201), JSON.stringify(result.body));
  return result.body;
}

for (const engine of [chromium, firefox]) {
  const browser = await engine.launch();
  try {
    const options = { baseURL, ignoreHTTPSErrors: true, viewport: { width: 760, height: 900 } };
    const board = await browser.newPage(options);
    const worker = await browser.newPage(options);
    await board.goto("/");
    const report = await write(board, "/api/v1/reports/", {
      client_uuid: randomUUID(), language: "en", description: "Synthetic M09 fixture", source: "unknown",
    }, { proof: randomBytes(32).toString("base64url") });
    await login(board, dispatcher);
    const incident = await write(board, "/api/v1/incidents/", {});
    const incidentUrl = `/api/v1/incidents/${incident.id}/`;
    const review = await write(board, incidentUrl, { state: "under_review" }, { method: "PATCH", version: incident.version });
    await write(board, incidentUrl + "report-links/", { report_id: report.report_id, reason: "Synthetic evidence" });
    const verified = await write(board, incidentUrl, { state: "verified" }, { method: "PATCH", version: review.version + 1 });
    const decision = await write(board, incidentUrl + "decisions/", {
      decision: "Synthetic review", rationale: "Human-reviewed simulation", operation_id: randomUUID(),
    }, { version: verified.version });
    const resource = await write(board, "/api/v1/resources/", { code: `SIM-M09-${randomUUID().slice(0, 8)}`, category: "synthetic" });
    const assignment = await write(board, "/api/v1/assignments/", { resource_id: resource.id, decision_id: decision.id, responder_id: membership });
    const assignmentUrl = `/api/v1/assignments/${assignment.id}/`;
    await write(board, assignmentUrl, { state: "reserved" }, { method: "PATCH", version: assignment.version });

    await board.goto(`/?dispatch=${incident.id}`);
    const panel = board.getByRole("region", { name: "Synthetic victims" });
    for (const alias of ["SIM-A", "SIM-B"]) {
      await panel.getByLabel("Synthetic alias").fill(alias);
      await panel.getByRole("button", { name: "Register victim" }).click();
      await expect(panel.getByRole("region", { name: "Handover preparation" }).getByRole("heading")).toContainText(alias);
    }
    const victim = await panel.getByRole("combobox", { name: "Victim", exact: true }).inputValue();
    const otherIncident = await write(board, "/api/v1/incidents/", {});
    await write(board, `/api/v1/victims/${victim}/observations/`, {
      incident_id: otherIncident.id, observed_at: "2026-12-18T09:30:00Z", observation: "Synthetic wrong association",
    }, { status: 404 });

    await login(worker, responder);
    const inaccessible = () => worker.evaluate(async (id) => (await fetch(`/api/v1/victims/${id}/`)).status, victim);
    assert.equal(await inaccessible(), 404);
    await worker.getByLabel("Simulated assignment ID").fill(assignment.id);
    await worker.getByRole("button", { name: "Open simulated assignment" }).click();
    await expect(worker.getByRole("region", { name: "Synthetic victims" })).toHaveCount(0);
    await worker.getByRole("button", { name: "Accept assignment" }).click();
    const responsePanel = worker.getByRole("region", { name: "Synthetic victims" });
    await responsePanel.getByRole("combobox", { name: "Victim", exact: true }).selectOption(victim);
    const notes = ["Synthetic blue tag observed", "Synthetic orange bag observed"];
    for (const note of notes) {
      await responsePanel.getByLabel("Observation time").fill("2026-12-18T08:15");
      await responsePanel.getByLabel("Non-diagnostic observation").fill(note);
      await responsePanel.getByRole("button", { name: "Add observation" }).click();
      await expect(responsePanel.getByText(note, { exact: true })).toBeVisible();
    }
    await board.reload();
    await panel.getByRole("combobox", { name: "Victim", exact: true }).selectOption(victim);
    const summary = panel.getByRole("region", { name: "Handover preparation" });
    await expect(summary.locator("ol p")).toHaveText(notes);
    await panel.getByRole("combobox", { name: "Victim", exact: true }).selectOption({ label: "SIM-A" });
    await expect(summary.getByText("No observations recorded.")).toBeVisible();
    await worker.getByRole("button", { name: "Start assignment" }).click();
    await worker.getByRole("button", { name: "Complete assignment" }).click();
    await expect(responsePanel).toHaveCount(0);
    assert.equal(await inaccessible(), 404);
    console.log(`PASS M09 HTTPS ${engine.name()} ${browser.version()}: distinct victims, ordered summaries, exact assignment and denied mismatch`);
  } finally { await browser.close(); }
}
