import assert from "node:assert/strict";
import { randomBytes, randomUUID } from "node:crypto";
import { chromium, expect as baseExpect, firefox } from "@playwright/test";

const expect = baseExpect.configure({ timeout: 15000 });

const { RESQ_BROWSER_URL: baseURL, RESQ_M13_SENDER: sender, RESQ_M13_RESPONDER: responder,
  RESQ_M13_MEMBERSHIP: membership, RESQ_M13_PASSWORD: password } = process.env;
if (!baseURL?.startsWith("https://127.0.0.1:") || ![sender, responder, membership, password].every(Boolean)) {
  throw new Error("Set isolated HTTPS and M13 fixtures.");
}

const stage3 = process.env.RESQ_RELEASE_PROFILE === "stage3";

async function login(page, actor) {
  await page.goto("/");
  await expect(page.getByRole("status")).toHaveText("Ready");
  await page.getByLabel("Login", { exact: true }).fill(actor);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page.getByRole("button", { name: "Sign out", exact: true })).toBeVisible();
}

async function send(page, endpoint, body, { method = "POST", version, proof, status } = {}) {
  const result = await page.evaluate(async ({ endpoint, body, method, version, proof }) => {
    const csrf = await fetch("/api/v1/auth/csrf/");
    if (!csrf.ok) throw new Error(`CSRF preparation returned ${csrf.status}`);
    const { csrf_token } = await csrf.json();
    const headers = { "Content-Type": "application/json", "X-CSRFToken": csrf_token };
    if (version) headers["If-Match"] = '"' + version + '"';
    if (proof) headers["X-Receipt-Proof"] = proof;
    const response = await fetch(endpoint, { method, headers, body: JSON.stringify(body) });
    return { status: response.status, body: await response.json() };
  }, { endpoint, body, method, version, proof });
  assert.equal(result.status, status ?? (method === "POST" ? 201 : 200), JSON.stringify(result.body));
  return result.body;
}

for (const engine of [chromium, firefox]) {
  const browser = await engine.launch();
  try {
    const options = { baseURL, ignoreHTTPSErrors: true };
    const dispatcher = await browser.newPage(options);
    const receiver = await browser.newPage(options);
    const errors = [];
    for (const page of [dispatcher, receiver]) page.on("pageerror", (error) => errors.push(error.message));
    await dispatcher.goto("/");
    let offlineReport;
    if (stage3) {
      const witness = await browser.newContext(options);
      const page = await witness.newPage();
      await page.goto("/");
      await page.waitForFunction(() => !!navigator.serviceWorker.controller);
      await expect(page.getByRole("button", { name: "Submit report", exact: true })).toBeEnabled();
      await witness.setOffline(true);
      await page.locator('[name="description"]').fill("Synthetic offline duplicate");
      await page.locator('[name="longitude"]').fill("80.25");
      await page.locator('[name="latitude"]').fill("13.08");
      await page.getByRole("button", { name: /queue/i }).click();
      const queue = page.getByRole("region", { name: "Offline reports" });
      await expect(queue.getByText(/Queued on this device/)).toBeVisible();
      await page.reload();
      await expect(queue.getByText(/Queued on this device/)).toBeVisible();
      const synced = page.waitForResponse((response) => response.url().endsWith("/api/v1/reports/")
        && response.request().method() === "POST" && response.ok());
      await witness.setOffline(false);
      offlineReport = await (await synced).json();
      await expect(queue.getByText(/Server received/)).toBeVisible();
      await witness.close();
    }
    const report = await send(dispatcher, "/api/v1/reports/", {
      client_uuid: randomUUID(), language: "en", description: "Synthetic M13 fixture",
      source: "manual", point: [80.25, 13.08], accuracy_m: 10,
    }, { proof: randomBytes(32).toString("base64url") });
    await login(dispatcher, sender);
    const observation = await send(dispatcher, "/api/v1/location-observations/", { source: "report", report_id: report.report_id });
    const location = await send(dispatcher, `/api/v1/location-observations/${observation.id}/resolutions/`, {
      point: [80.25, 13.08], accuracy_m: 10, rationale: "Synthetic reviewed location",
    });
    const incident = await send(dispatcher, "/api/v1/incidents/", { resolution_id: location.id });
    const incidentURL = `/api/v1/incidents/${incident.id}/`;
    const review = await send(dispatcher, incidentURL, { state: "under_review" }, { method: "PATCH", version: incident.version });
    await send(dispatcher, incidentURL + "report-links/", { report_id: report.report_id, reason: "Synthetic anchor" });
    if (stage3) {
      await send(dispatcher, incidentURL + "report-links/", {
        report_id: offlineReport.report_id, reason: "Human reconciled synthetic offline duplicate",
      });
      const hazard = await send(dispatcher, "/api/v1/hazard-observations/", {
        incident_id: incident.id, report_id: report.report_id, source: "Synthetic witness",
        observed_at: new Date().toISOString(), statement: "Synthetic hazard display fixture",
      });
      const reviewed = await send(dispatcher, `/api/v1/hazard-observations/${hazard.id}/`,
        { state: "reviewed" }, { method: "PATCH", version: hazard.version });
      assert.equal(reviewed.state, "reviewed");
      for (const alias of ["SIM-A", "SIM-B"]) {
        const victim = await send(dispatcher, "/api/v1/victims/", { incident_id: incident.id, alias });
        await send(dispatcher, `/api/v1/victims/${victim.id}/observations/`, {
          incident_id: incident.id, observed_at: new Date().toISOString(), observation: `Synthetic fixture ${alias}`,
        });
      }
      const admin = await browser.newPage(options);
      await login(admin, process.env.RESQ_M02_ADMIN);
      await admin.getByRole("button", { name: "Message & assignment access", exact: true }).click();
      const editor = admin.getByRole("region", { name: "Guidance publication" });
      const topic = `Synthetic Stage 3 catalogue ${incident.id}`;
      await editor.getByLabel("Article topic").fill(topic);
      await editor.getByRole("button", { name: "Create article", exact: true }).click();
      await editor.getByRole("combobox", { name: "Article", exact: true }).selectOption({ label: topic });
      const content = `Synthetic display fixture for ${topic}`;
      await editor.getByLabel("Draft content").fill(content);
      await editor.getByRole("button", { name: "Save draft", exact: true }).click();
      const draft = editor.locator("article").filter({ has: editor.getByText(content, { exact: true }) });
      await draft.getByRole("button", { name: "Approve", exact: true }).click();
      const publishing = admin.waitForResponse((response) => response.url().includes("/api/v1/guidance-versions/")
        && response.request().method() === "PATCH");
      await draft.getByRole("button", { name: "Publish", exact: true }).click();
      assert.equal((await publishing).status(), 200);
      await expect(draft.getByText("published", { exact: true })).toBeVisible();
      await admin.goto("/guidance/");
      const published = admin.getByRole("heading", { name: topic, exact: true });
      await expect(async () => {
        const more = admin.getByRole("button", { name: "Load more", exact: true });
        if (await more.isVisible()) await more.click();
        else await admin.getByRole("button", { name: "Refresh guidance" }).click();
        await expect(published).toBeVisible({ timeout: 5000 });
      }).toPass({ timeout: 30000 });
      await admin.close();
    }
    const verified = await send(dispatcher, incidentURL, { state: "verified" }, { method: "PATCH", version: review.version + (stage3 ? 2 : 1) });
    const decisions = [];
    for (const index of [1, 2]) {
      decisions.push(await send(dispatcher, incidentURL + "decisions/", {
        decision: `Synthetic resource review ${index}`, rationale: "Human reviewed simulated reservation", operation_id: randomUUID(),
      }, { version: verified.version }));
    }
    const board = dispatcher.getByRole("region", { name: "Dispatcher command center" });
    await board.getByLabel("Incident ID", { exact: true }).fill(incident.id);
    await board.getByRole("button", { name: "Apply", exact: true }).click();
    await board.getByRole("navigation").getByRole("button", { name: new RegExp(incident.id) }).click();
    const panel = board.getByRole("region", { name: "Simulated resource coordination" });
    const code = `SIM-${randomUUID().slice(0, 8)}`;
    await panel.getByLabel("Resource code").fill(code);
    await panel.getByRole("button", { name: "Register simulated resource" }).click();
    const inventory = panel.locator(".resource-inventory li").filter({ hasText: code });
    await expect(inventory).toContainText("Available to reserve");
    await panel.getByRole("combobox", { name: /^Resource/ }).selectOption({ label: code });
    await panel.getByLabel("Reviewed decision").selectOption(decisions[0].id);
    await panel.getByLabel("Responder membership ID").fill(membership);
    await panel.getByRole("button", { name: "Propose simulated assignment" }).click();
    await expect(panel.locator(".assignment-status")).toHaveText("proposed");
    const id = await panel.getByLabel("Simulated assignment ID").inputValue();
    const url = `/api/v1/assignments/${id}/`;
    const proposal = await (await dispatcher.request.get(url)).json();
    const loser = await send(dispatcher, "/api/v1/assignments/", {
      resource_id: proposal.resource_id, decision_id: decisions[1].id, responder_id: membership,
    });
    const reserveResponse = dispatcher.waitForResponse((response) => response.url().endsWith(url) && response.request().method() === "PATCH", { timeout: 10000 });
    await panel.getByRole("button", { name: "Reserve resource" }).click();
    const reservedResponse = await reserveResponse;
    assert.equal(reservedResponse.status(), 200, JSON.stringify(await reservedResponse.json()));
    await expect(panel.locator(".assignment-status")).toHaveText("reserved");
    assert.equal((await send(dispatcher, `/api/v1/assignments/${loser.id}/`, { state: "reserved" }, {
      method: "PATCH", version: loser.version, status: 409,
    })).code, "resource_unavailable");
    await send(dispatcher, `/api/v1/assignments/${loser.id}/`, { state: "cancelled" }, { method: "PATCH", version: loser.version });

    const message = await send(dispatcher, "/api/v1/messages/", {
      incident_id: incident.id, decision_id: decisions[0].id, recipient_id: membership, template: "incident_review",
    });
    await login(receiver, responder);
    await receiver.getByRole("button", { name: "Message & assignment access", exact: true }).click();
    const communications = receiver.getByRole("region", { name: "Simulated message access" });
    await communications.getByLabel("Simulated message ID").fill(message.id);
    await communications.getByRole("button", { name: "Open simulated message" }).click();
    await expect.poll(async () => (await (await receiver.request.get(`/api/v1/messages/${message.id}/attempts/`)).json()).state).toBe("delivered");
    await expect(async () => {
      await communications.getByRole("button", { name: "Refresh message" }).click();
      await expect(communications.locator(".communication-state")).toHaveText("delivered", { timeout: 5000 });
    }).toPass({ timeout: 30000 });
    await communications.getByRole("button", { name: "Acknowledge simulated message" }).click();
    await expect(communications.locator(".communication-state")).toHaveText("acknowledged");

    const access = receiver.getByRole("region", { name: "Simulated assignment access" });
    await expect(receiver.getByRole("button", { name: "Dispatch", exact: true })).toHaveCount(0);
    await receiver.getByRole("button", { name: "Dispatcher access", exact: true }).click();
    await expect(receiver.getByRole("region", { name: "Dispatcher command center" }).getByRole("alert"))
      .toHaveText("Dispatcher access is required for this organization.");
    await receiver.getByRole("button", { name: "Message & assignment access", exact: true }).click();
    await access.getByLabel("Simulated assignment ID").fill(id);
    await access.getByRole("button", { name: "Open simulated assignment" }).click();
    await expect(access.locator(".assignment-status")).toHaveText("reserved");
    await access.getByRole("button", { name: "Accept assignment" }).click();
    await expect(access.locator(".assignment-status")).toHaveText("accepted");
    await access.getByRole("button", { name: "Start assignment" }).click();
    await expect(access.locator(".assignment-status")).toHaveText("active");
    const resolved = await send(dispatcher, incidentURL, { state: "resolved" }, { method: "PATCH", version: verified.version });
    assert.equal((await send(dispatcher, incidentURL, { state: "closed" }, {
      method: "PATCH", version: resolved.version, status: 409,
    })).code, "open_assignments");
    await access.getByRole("button", { name: "Complete assignment" }).click();
    await expect(access.locator(".assignment-status")).toHaveText("completed");
    await send(dispatcher, incidentURL, { state: "closed" }, { method: "PATCH", version: resolved.version });
    await dispatcher.reload();
    await expect(panel.locator(".assignment-status")).toHaveText("completed");
    await expect(panel.getByText(/Assignment completed.*Actor/)).toBeVisible();
    await expect(inventory).toContainText("Available to reserve");
    await expect(board.getByText("closed", { exact: true }).last()).toBeVisible();
    assert.deepEqual(errors, []);
    console.log(stage3 ? "PASS Stage 3 HTTPS" : "PASS M13 HTTPS", engine.name(), browser.version(),
      stage3 ? "offline, location, duplicates, hazard, victims, guidance, decision, mock delivery, assignment and guarded closure"
        : "resource, conflict, exact responder, separate message, release, closure and reload");
  } finally {
    await browser.close();
  }
}
