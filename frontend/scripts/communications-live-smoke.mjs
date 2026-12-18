import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { randomBytes, randomUUID } from "node:crypto";
import { chromium, expect, firefox } from "@playwright/test";

const {
  RESQ_BROWSER_URL: baseURL, RESQ_M16_SENDER: sender, RESQ_M16_RECIPIENT: recipient,
  RESQ_M16_MEMBERSHIP: membership, RESQ_M16_PASSWORD: password, RESQ_M16_TLS_OVERLAY: overlay,
} = process.env;
if (!baseURL?.startsWith("https://127.0.0.1:") || ![sender, recipient, membership, password, overlay].every(Boolean)) {
  throw new Error("Set isolated HTTPS and M16 fixtures.");
}

function worker(failureId) {
  const args = ["compose", "--env-file", ".venv/m00-test.env", "-p", "resq-m16-live",
    "-f", "compose.yaml", "-f", overlay, "run", "--rm", "--no-deps", "communications",
    ".venv/bin/python", "manage.py", "run_communications", "--once"];
  if (failureId) args.push("--fail-message", failureId);
  execFileSync("docker", args, { cwd: new URL("../../", import.meta.url), stdio: ["ignore", "ignore", "pipe"] });
}

async function login(page, actor) {
  await page.goto("/");
  await expect(page.getByRole("status")).toHaveText("Ready");
  await page.getByLabel("Login", { exact: true }).fill(actor);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("button", { name: "Sign out", exact: true })).toBeVisible();
}

async function send(page, endpoint, body, { method = "POST", version, proof } = {}) {
  const response = await page.evaluate(async ({ endpoint, body, method, version, proof }) => {
    const { csrf_token } = await (await fetch("/api/v1/auth/csrf/")).json();
    const headers = { "Content-Type": "application/json", "X-CSRFToken": csrf_token };
    if (version) headers["If-Match"] = '"' + version + '"';
    if (proof) headers["X-Receipt-Proof"] = proof;
    const response = await fetch(endpoint, { method, headers, body: JSON.stringify(body) });
    return { status: response.status, body: await response.json() };
  }, { endpoint, body, method, version, proof });
  assert.equal(response.status, method === "POST" ? 201 : 200, JSON.stringify(response.body));
  return response.body;
}

for (const engine of [chromium, firefox]) {
  const browser = await engine.launch();
  try {
    const dispatcher = await browser.newPage({ baseURL, ignoreHTTPSErrors: true });
    const receiver = await browser.newPage({ baseURL, ignoreHTTPSErrors: true });
    const errors = [];
    dispatcher.on("pageerror", (error) => errors.push(error.message));
    receiver.on("pageerror", (error) => errors.push(error.message));
    await dispatcher.goto("/");
    const report = await send(dispatcher, "/api/v1/reports/", {
      client_uuid: randomUUID(), language: "en", description: "Synthetic M16 fixture",
      source: "manual", point: [80.25, 13.08], accuracy_m: 10,
    }, { proof: randomBytes(32).toString("base64url") });
    await login(dispatcher, sender);
    const observation = await send(dispatcher, "/api/v1/location-observations/", { source: "report", report_id: report.report_id });
    const resolution = await send(dispatcher, `/api/v1/location-observations/${observation.id}/resolutions/`, {
      point: [80.25, 13.08], accuracy_m: 10, rationale: "Synthetic reviewed location",
    });
    const incident = await send(dispatcher, "/api/v1/incidents/", { resolution_id: resolution.id });
    const reviewed = await send(dispatcher, `/api/v1/incidents/${incident.id}/`, { state: "under_review" }, { method: "PATCH", version: incident.version });
    await send(dispatcher, `/api/v1/incidents/${incident.id}/decisions/`, {
      decision: "Synthetic coordination review", rationale: "Exercise local mock only", operation_id: randomUUID(),
    }, { version: reviewed.version });
    const board = dispatcher.getByRole("region", { name: "Dispatcher command center" });
    await board.getByLabel("Incident ID", { exact: true }).fill(incident.id);
    await board.getByRole("button", { name: "Apply", exact: true }).click();
    await board.getByRole("navigation").getByRole("button", { name: new RegExp(incident.id) }).click();
    const panel = board.getByRole("region", { name: "Simulated incident communications" });
    await panel.getByLabel("Recipient membership ID").fill(membership);
    await panel.getByRole("button", { name: "Queue simulated message" }).click();
    await expect(panel.locator(".communication-state")).toHaveText("queued");
    const id = await panel.getByLabel("Simulated message ID").inputValue();
    assert.ok(id);
    async function refresh(state) {
      await panel.getByRole("button", { name: "Refresh message" }).click();
      await expect(panel.locator(".communication-state")).toHaveText(state);
    }
    worker();
    await refresh("sent");
    worker(id);
    await refresh("failed");
    await expect(panel.getByText(/mock failure/)).toBeVisible();
    await panel.getByRole("button", { name: "Retry simulated delivery" }).click();
    await expect(panel.locator(".communication-state")).toHaveText("queued");
    worker();
    worker();
    await refresh("delivered");

    await login(receiver, recipient);
    const recipientPanel = receiver.getByRole("region", { name: "Simulated message access" });
    await recipientPanel.getByLabel("Simulated message ID").fill(id);
    await recipientPanel.getByRole("button", { name: "Open simulated message" }).click();
    await expect(recipientPanel.locator(".communication-state")).toHaveText("delivered");
    await recipientPanel.getByRole("button", { name: "Acknowledge simulated message" }).click();
    await expect(recipientPanel.locator(".communication-state")).toHaveText("acknowledged");
    await dispatcher.reload();
    await expect(panel.locator(".communication-state")).toHaveText("acknowledged");
    await expect(panel.getByText(/Recipient acknowledged/)).toBeVisible();
    await expect(panel.getByText(/Attempt 1/)).toBeVisible();
    await expect(panel.getByText(/Attempt 2/)).toBeVisible();
    assert.deepEqual(errors, []);
    console.log("PASS M16 HTTPS", engine.name(), browser.version(), "queue, sent, failure, retry, delivery, exact acknowledgement and reload");
  } finally {
    await browser.close();
  }
}
