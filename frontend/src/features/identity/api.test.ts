import { afterEach, describe, expect, it, vi } from "vitest";

import { readAll, requestIdentity } from "./api";

afterEach(() => vi.unstubAllGlobals());

describe("M01 identity API", () => {
  it("returns an expired form submission to the sign-in flow without replaying it", async () => {
    const fetch = vi.fn()
      .mockResolvedValueOnce(Response.json({ csrf_token: "fixture-token" }))
      .mockResolvedValueOnce(Response.json({ code: "authentication_required" }, { status: 401 }));
    vi.stubGlobal("fetch", fetch);
    await expect(requestIdentity("API-011", {
      method: "PATCH", id: "membership", scope: "organization", version: 2, body: { state: "active" },
    })).rejects.toMatchObject({ status: 401 });
    expect(fetch).toHaveBeenCalledTimes(2);
    const [, options] = fetch.mock.calls[1];
    expect(options.headers.get("X-CSRFToken")).toBe("fixture-token");
    expect(options.headers.get("X-Organization-ID")).toBe("organization");
    expect(options.headers.get("If-Match")).toBe('"2"');
  });

  it("keeps pagination requests bound to the selected organization", async () => {
    const fetch = vi.fn()
      .mockResolvedValueOnce(Response.json({ items: [{ id: "first" }], next_cursor: "opaque+cursor" }))
      .mockResolvedValueOnce(Response.json({ items: [{ id: "second" }], next_cursor: null }));
    vi.stubGlobal("fetch", fetch);
    expect(await readAll("API-009", { scope: "organization" })).toEqual([{ id: "first" }, { id: "second" }]);
    const [url, options] = fetch.mock.calls[1];
    expect(url).toBe("/api/v1/memberships/?cursor=opaque%2Bcursor");
    expect(options.headers.get("X-Organization-ID")).toBe("organization");
  });
});


it("refuses to send receipt proof over HTTP", async () => {
  const fetch = vi.fn();
  vi.stubGlobal("fetch", fetch);
  vi.stubGlobal("window", { location: { protocol: "http:" } });
  await expect(requestIdentity("API-016", {
    method: "POST", id: "report", receiptProof: "synthetic",
  })).rejects.toMatchObject({ status: 400 });
  expect(fetch).not.toHaveBeenCalled();
});

it("keeps dispatcher search filters on subsequent queue pages", async () => {
  const fetch = vi.fn().mockResolvedValueOnce(Response.json({ items: [], next_cursor: null, counts: {} }));
  vi.stubGlobal("fetch", fetch);
  const query = new URLSearchParams({ q: "abc", state: "under_review", sort: "oldest" });
  await requestIdentity("API-054", { query, cursor: "opaque+cursor", scope: "organization" });
  const [url, options] = fetch.mock.calls[0];
  expect(url).toBe("/api/v1/dispatch/queue/?q=abc&state=under_review&sort=oldest&cursor=opaque%2Bcursor");
  expect(options.headers.get("X-Organization-ID")).toBe("organization");
  expect(query.has("cursor")).toBe(false);
});
