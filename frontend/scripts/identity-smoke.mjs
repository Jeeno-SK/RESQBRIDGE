import assert from "node:assert/strict";

import { chromium, firefox } from "@playwright/test";

const baseURL = process.env.RESQ_BROWSER_URL ?? "http://127.0.0.1:5173";

for (const engine of [chromium, firefox]) {
  const browser = await engine.launch();
  try {
    const page = await browser.newPage({ baseURL });
    let writes = 0;
    const id = "f130aeb7-be86-4a19-b44f-8657a8422e80";
    await page.route("**/api/v1/auth/csrf/", (route) =>
      route.fulfill({ json: { csrf_token: "browser-fixture" } }));
    await page.route("**/api/v1/auth/session/", (route) => {
      if (route.request().method() === "GET") return route.fulfill({ status: 401 });
      return route.fulfill({ json: { user_id: id, can_create_organization: true } });
    });
    await page.route("**/api/v1/organizations/", (route) => {
      if (route.request().method() === "GET") {
        return route.fulfill({ json: { items: [], next_cursor: null } });
      }
      writes += 1;
      return route.fulfill({ status: 401, json: { code: "authentication_required" } });
    });
    await page.goto("/");
    await page.getByLabel("Login", { exact: true }).fill("synthetic");
    await page.getByLabel("Password", { exact: true }).fill("synthetic");
    await page.getByRole("button", { name: "Sign in", exact: true }).click();
    await page.getByLabel("Organization code").fill("synthetic");
    await page.getByLabel("Display name").fill("Synthetic");
    await page.getByRole("button", { name: "Create organization" }).click();
    await page.getByRole("alert").getByText("Sign in again to continue.").waitFor();
    await page.getByRole("button", { name: "Sign in", exact: true }).waitFor();
    assert.equal(writes, 1);
    assert.equal(await page.getByRole("button", { name: "Create organization" }).count(), 0);
    console.log(`PASS TC-M01-007 ${engine.name()} ${browser.version()}`);
  } finally {
    await browser.close();
  }
}
