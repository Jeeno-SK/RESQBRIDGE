import { afterEach, describe, expect, it, vi } from "vitest";
import { readReadiness } from "../api";

afterEach(() => vi.unstubAllGlobals());

describe("readiness", () => {
  it("accepts the canonical healthy payload", async () => {
    const fetch = vi.fn().mockResolvedValue(Response.json({ status: "ok" }));
    vi.stubGlobal("fetch", fetch);
    await expect(readReadiness()).resolves.toBe("ok");
    expect(fetch).toHaveBeenCalledWith("/api/v1/health/ready/", expect.objectContaining({ cache: "no-store" }));
  });

  it("maps a dependency failure to unavailable", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null, { status: 503 })));
    await expect(readReadiness()).resolves.toBe("unavailable");
  });

  it("rejects unexpected state", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(Response.json({ status: "unexpected" })));
    await expect(readReadiness()).rejects.toThrow("Invalid health response");
  });
});
