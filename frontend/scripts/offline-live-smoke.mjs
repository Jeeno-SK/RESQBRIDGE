import assert from "node:assert/strict";
import { chromium, firefox } from "@playwright/test";

const url = process.env.RESQ_BROWSER_URL;
assert.equal(new URL(url).protocol, "https:");
const fixture = { login: process.env.RESQ_M03_REPORTER, password: process.env.RESQ_M03_PASSWORD };
assert.ok(fixture.login && fixture.password, "Supply the isolated synthetic reporter fixture");

async function rows(page, name) {
  return page.evaluate((store) => new Promise((resolve, reject) => {
    const open = indexedDB.open("resqbridge-reporting");
    open.onerror = () => reject(open.error);
    open.onsuccess = () => {
      const db = open.result;
      const tx = db.transaction(store);
      const request = tx.objectStore(store).getAll();
      request.onsuccess = () => resolve(request.result);
      request.onerror = () => reject(request.error);
      tx.oncomplete = () => db.close();
    };
  }), name);
}

async function session(page) {
  await page.getByLabel("Login", { exact: true }).fill(fixture.login);
  await page.getByLabel("Password", { exact: true }).fill(fixture.password);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await page.getByRole("button", { name: "Sign out", exact: true }).waitFor();
  if (process.env.RESQ_RELEASE_PROFILE === "stage3") {
    await page.getByRole("button", { name: "Witness reporting", exact: true }).click();
  }
}

for (const [name, engine] of Object.entries({ chromium, firefox })) {
  const browser = await engine.launch();
  try {
    const context = await browser.newContext({ ignoreHTTPSErrors: true });
    const page = await context.newPage();
    await page.goto(url);
    await page.waitForFunction(() => navigator.serviceWorker.controller !== null);
    const form = page.getByRole("region", { name: "Witness report" });
    const description = form.getByLabel("What did you observe?");
    const queue = form.getByRole("region", { name: "Offline reports" });
    await description.fill(`Synthetic draft ${name}`);
    await form.getByText("Draft saved on this device", { exact: true }).waitFor();
    const [{ id }] = await rows(page, "drafts");
    await context.setOffline(true);
    await page.reload();
    await page.waitForFunction(() => document.querySelector('[name="description"]')?.value.startsWith("Synthetic draft"));
    await form.getByRole("button", { name: "Queue report", exact: true }).click();
    await queue.getByText(/Queued on this device/).waitFor();
    await page.reload();
    await queue.getByText(/Queued on this device/).waitFor();
    assert.equal((await rows(page, "submissions"))[0].payload.client_uuid, id);
    assert.equal(await queue.getByText(/Server received/).count(), 0);

    const attempts = [];
    const receipts = [];
    await page.route("**/api/v1/reports/", async (route) => {
      attempts.push(route.request().postDataJSON().client_uuid);
      await queue.getByText(/^Synchronizing/).waitFor();
      const response = await route.fetch();
      assert.equal(response.status(), 201);
      receipts.push(await response.json());
      if (attempts.length === 1) await route.abort("failed");
      else await route.fulfill({ response });
    });
    await context.setOffline(false);
    await queue.getByText(/Server received/).waitFor();
    assert.deepEqual(attempts, [id, id]);
    assert.deepEqual(receipts[1], receipts[0]);
    assert.equal((await rows(page, "submissions")).length, 0);
    for (const cache of await page.evaluate(() => caches.keys())) {
      const paths = await page.evaluate(async (key) => (await (await caches.open(key)).keys()).map((request) => new URL(request.url).pathname), cache);
      assert.ok(paths.every((path) => path === "/" || path.startsWith("/assets/")));
    }
    await page.unroute("**/api/v1/reports/");
    await form.getByRole("button", { name: "New report", exact: true }).click();
    await page.route("**/api/v1/reports/", (route) => route.fulfill({ status: 422, json: {} }));
    await description.fill("Synthetic rejected submission");
    await form.getByRole("button", { name: "Submit report", exact: true }).click();
    const failed = queue.getByRole("listitem").filter({ hasText: "Synchronization failed" });
    await failed.getByText("The server rejected this submission.").waitFor();
    await failed.getByRole("button", { name: "Remove from this device" }).click();
    await failed.waitFor({ state: "hidden" });
    await page.unroute("**/api/v1/reports/");

    await context.setOffline(true);
    await description.fill("Synthetic expiry evidence");
    await form.getByRole("button", { name: "Queue report", exact: true }).click();
    await queue.getByText(/Queued on this device/).waitFor();
    await page.evaluate(() => new Promise((resolve, reject) => {
      const open = indexedDB.open("resqbridge-reporting");
      open.onsuccess = () => {
        const db = open.result;
        const tx = db.transaction("sync", "readwrite");
        tx.oncomplete = () => { db.close(); resolve(); };
        tx.onerror = () => reject(tx.error);
        const store = tx.objectStore("sync");
        const read = store.getAll();
        read.onsuccess = () => {
          const entry = read.result.find((row) => row.state === "queued");
          store.put({ ...entry, expires: Date.now() - 1 });
        };
      };
    }));
    await queue.getByText(/^Expired/).waitFor();
    assert.equal((await rows(page, "submissions")).length, 0);
    await context.setOffline(false);

    await session(page);
    await description.fill("Synthetic signed-in offline replay");
    await form.getByText("Draft saved on this device", { exact: true }).waitFor();
    await context.setOffline(true);
    await form.getByRole("button", { name: "Queue report", exact: true }).click();
    await queue.getByText(/Queued on this device/).waitFor();
    await context.clearCookies();
    await context.setOffline(false);
    await queue.getByText(/Queued on this device/).waitFor({ state: "hidden" });
    assert.equal((await rows(page, "submissions")).length, 1);
    await page.reload();
    await session(page);
    await queue.getByText(/Server received/).waitFor();
    assert.equal((await rows(page, "submissions")).length, 0);
    console.log(`${name} M05 HTTPS acceptance passed`);
  } finally {
    await browser.close();
  }
}
