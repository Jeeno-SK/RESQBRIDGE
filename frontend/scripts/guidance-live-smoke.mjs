import assert from "node:assert/strict";
import { chromium, expect, firefox } from "@playwright/test";

const { RESQ_BROWSER_URL: baseURL, RESQ_M02_ADMIN: admin, RESQ_M02_PASSWORD: password } = process.env;
assert.ok(baseURL?.startsWith("https://127.0.0.1:") && admin && password);

for (const engine of [chromium, firefox]) {
  const browser = await engine.launch();
  try {
    const ctx = await browser.newContext({ baseURL, ignoreHTTPSErrors: true, viewport: { width: 760, height: 900 } });
    const reader = await ctx.newPage();
    await reader.goto("/guidance/");
    await expect(reader.getByText("Simulation prototype.", { exact: false })).toBeVisible();
    await expect(reader.getByText("In a real emergency, contact your local official emergency services.", { exact: false })).toBeVisible();
    await reader.waitForFunction(() => !!navigator.serviceWorker.controller);
    const administrator = await browser.newPage({ baseURL, ignoreHTTPSErrors: true });
    await administrator.goto("/");
    await administrator.getByLabel("Login", { exact: true }).fill(admin);
    await administrator.getByLabel("Password", { exact: true }).fill(password);
    await administrator.getByRole("button", { name: "Sign in", exact: true }).click();
    if (process.env.RESQ_RELEASE_PROFILE === "stage3") {
      await administrator.getByRole("button", { name: "Message & assignment access", exact: true }).click();
    }
    const editor = administrator.getByRole("region", { name: "Guidance publication" });
    const topic = `Synthetic catalogue ${engine.name()} ${Date.now()}`;
    await editor.getByLabel("Article topic").fill(topic);
    await editor.getByRole("button", { name: "Create article", exact: true }).click();
    await expect(editor.getByRole("combobox", { name: "Article", exact: true }).getByRole("option", { name: topic })).toBeAttached();
    await editor.getByRole("combobox", { name: "Article", exact: true }).selectOption({ label: topic });

    async function draft(content, language) {
      await editor.getByLabel("Draft language").selectOption(language);
      await editor.getByLabel("Draft content").fill(content);
      await editor.getByRole("button", { name: "Save draft", exact: true }).click();
      const row = editor.locator("article").filter({ has: administrator.getByText(content, { exact: true }) });
      await expect(row).toBeVisible();
      return row;
    }

    const first = `Synthetic display fixture one for ${topic}`;
    const second = `Synthetic display fixture two for ${topic}`;
    const tamil = `உருவகக் காட்சிப் பதிவு · ${topic}`;
    const row = await draft(first, "en");
    await reader.getByRole("button", { name: "Refresh guidance" }).click();
    await expect(reader.getByRole("heading", { name: topic })).toHaveCount(0);
    await row.getByRole("button", { name: "Approve", exact: true }).click();
    await row.getByRole("button", { name: "Publish", exact: true }).click();
    await expect(row.getByText("published", { exact: true })).toBeVisible();
    await reader.getByRole("button", { name: "Refresh guidance" }).click();
    await expect(reader.locator("article").filter({ hasText: topic }).getByText(first)).toBeVisible();
    await reader.getByRole("button", { name: "தமிழ்", exact: true }).click();
    await expect(reader.getByText("உண்மையான அவசரநிலையில்", { exact: false })).toBeVisible();
    await expect(reader.getByRole("heading", { name: topic })).toHaveCount(0);
    const translation = await draft(tamil, "ta");
    await translation.getByRole("button", { name: "Approve", exact: true }).click();
    await translation.getByRole("button", { name: "Publish", exact: true }).click();
    await expect(translation.getByText("published", { exact: true })).toBeVisible();
    await reader.getByRole("button", { name: "வழிகாட்டலைப் புதுப்பி" }).click();
    await expect(reader.locator("article").filter({ hasText: topic }).getByText(tamil)).toBeVisible();
    const replacement = await draft(second, "en");
    await replacement.getByRole("button", { name: "Approve", exact: true }).click();
    await replacement.getByRole("button", { name: "Publish", exact: true }).click();
    await expect(row.getByText("withdrawn", { exact: true })).toBeVisible();
    await expect(row.getByText(/Approved .* by /)).toBeVisible();
    await expect(replacement.getByText(/Approved .* by /)).toBeVisible();
    await reader.getByRole("button", { name: "English", exact: true }).click();
    await expect(reader.locator("article").filter({ hasText: topic }).getByText(second)).toBeVisible();
    await ctx.setOffline(true);
    await expect(reader.getByText(/Offline. Published articles/)).toBeVisible();
    await expect(reader.getByText(second, { exact: true })).toHaveCount(0);
    await reader.reload();
    await expect(reader.getByText(/Offline. Published articles/)).toBeVisible();
    assert.deepEqual(await reader.evaluate(async () => (await (await caches.open("resqbridge-guidance-notice-v1")).keys()).map((request) => new URL(request.url).pathname)), ["/guidance/offline.html"]);
    assert.equal(await reader.locator("article").count(), 0);
    console.log(`PASS M10 ${engine.name()} ${browser.version()}: publication, translations, history and offline notices`);
  } finally { await browser.close(); }
}
