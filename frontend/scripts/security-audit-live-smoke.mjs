import assert from "node:assert/strict";

import { chromium, expect, firefox } from "@playwright/test";

const baseURL = process.env.RESQ_BROWSER_URL ?? "http://127.0.0.1:5197";
const {
  RESQ_M02_ADMIN: admin, RESQ_M02_AUDITOR: auditor, RESQ_M02_PASSWORD: password,
  RESQ_M02_AUDITOR_ID: auditorId, RESQ_M02_ORG: org,
} = process.env;

if (![admin, auditor, password, auditorId, org].every(Boolean)) {
  throw new Error("Supply the isolated M02 browser fixtures.");
}

for (const [engine, role] of [[chromium, "reporter"], [firefox, "dispatcher"]]) {
  const browser = await engine.launch();
  try {
    const page = await browser.newPage({ baseURL });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto("/");
    await expect(page.getByRole("status")).toHaveText("Ready");

    async function login(loginName) {
      await page.getByLabel("Login", { exact: true }).fill(loginName);
      await page.getByLabel("Password", { exact: true }).fill(password);
      await page.getByRole("button", { name: "Sign in", exact: true }).click();
      await expect(page.getByRole("button", { name: "Sign out" })).toBeEnabled();
    }

    await login(admin);
    await expect(page.getByRole("button", { name: "Audit", exact: true })).toHaveCount(0);
    const result = await page.evaluate(async ({ org, auditorId, role }) => {
      const { csrf_token } = await (await fetch("/api/v1/auth/csrf/")).json();
      const post = (userId) => fetch("/api/v1/memberships/", {
        method: "POST",
        headers: { "X-CSRFToken": csrf_token, "Content-Type": "application/json", "X-Organization-ID": org },
        body: JSON.stringify({ user_id: userId, role }),
      });
      const created = await post(auditorId);
      const denied = await post(crypto.randomUUID());
      const unauthorized = await fetch("/api/v1/audit-events/", { headers: { "X-Organization-ID": org } });
      return {
        createdStatus: created.status, deniedStatus: denied.status, unauthorized: unauthorized.status,
        createdId: created.headers.get("X-Request-ID"), deniedId: denied.headers.get("X-Request-ID"),
      };
    }, { org, auditorId, role });
    assert.equal(result.createdStatus, 201);
    assert.equal(result.deniedStatus, 404);
    assert.equal(result.unauthorized, 403);
    await page.getByRole("button", { name: "Sign out" }).click();
    await login(auditor);
    await expect(page.getByRole("button", { name: "Audit", exact: true })).toHaveAttribute("aria-pressed", "true");
    async function findEvent(label, resource, requestId) {
      const events = page.getByRole("region", { name: "Audit history" });
      const matching = events.getByText(requestId, { exact: true });
      const more = events.getByRole("button", { name: "More events", exact: true });
      const loaded = () => page.waitForResponse((response) => new URL(response.url()).pathname === resource && response.ok());
      let next = loaded();
      await events.getByRole("button", { name: label, exact: true }).click();
      while (true) {
        const { next_cursor } = await (await next).json();
        await expect(events.getByRole("button", { name: label, exact: true })).toBeEnabled();
        if (await matching.count() || !next_cursor) break;
        next = loaded();
        await more.click();
      }
      await expect(matching).toBeVisible();
    }
    await findEvent("Business events", "/api/v1/audit-events/", result.createdId);
    await findEvent("Security events", "/api/v1/security-events/", result.deniedId);
    await page.getByRole("button", { name: "Sign out" }).click();
    await expect(page.getByRole("heading", { name: "Audit history" })).toHaveCount(0);
    assert.deepEqual(errors, []);
    console.log(`PASS M02 live ${engine.name()} ${browser.version()}: scoped audit and security history, correlation, and logout`);
  } finally {
    await browser.close();
  }
}
