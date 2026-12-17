import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";

import { chromium, expect, firefox } from "@playwright/test";

const baseURL = process.env.RESQ_BROWSER_URL ?? "http://127.0.0.1:5196";
const { RESQ_M01_TEST_LOGIN: login, RESQ_M01_TEST_PASSWORD: password } = process.env;
if (!login || !password) throw new Error("Set the isolated synthetic test credentials.");

for (const engine of [chromium, firefox]) {
  const browser = await engine.launch();
  try {
    const page = await browser.newPage({ baseURL });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto("/");
    await expect(page.getByRole("status")).toHaveText("Ready");
    await page.getByLabel("Login", { exact: true }).fill(login);
    await page.getByLabel("Password", { exact: true }).fill(password);
    const loginResponse = page.waitForResponse((response) =>
      response.url().endsWith("/api/v1/auth/session/") && response.request().method() === "POST");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    assert.equal((await loginResponse).status(), 200);

    const code = `m01-browser-${randomUUID()}`;
    await page.getByLabel("Organization code").fill(code);
    await page.getByLabel("Display name").fill("Synthetic browser fixture");
    const createResponse = page.waitForResponse((response) =>
      response.url().endsWith("/api/v1/organizations/") && response.request().method() === "POST");
    await page.getByRole("button", { name: "Create organization" }).click();
    const created = await createResponse;
    assert.equal(created.status(), 201);
    const org = await created.json();
    await expect(page.getByRole("combobox", { name: "Organization", exact: true })).toHaveValue(org.id);
    await expect(page.getByText(/\u00b7 admin \u00b7 active/)).toHaveCount(1);
    await page.reload();
    await expect(page.getByRole("button", { name: "Sign out" })).toBeEnabled();
    await page.getByRole("button", { name: "Sign out" }).click();
    await expect(page.getByRole("button", { name: "Sign in", exact: true })).toBeEnabled();
    const session = await page.request.get("/api/v1/auth/session/");
    assert.equal(session.status(), 401);
    assert.deepEqual(errors, []);
    console.log(`PASS M01 live ${engine.name()} ${browser.version()}: CSRF, login, organization, membership and logout`);
  } finally {
    await browser.close();
  }
}
