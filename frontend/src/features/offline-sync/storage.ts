import Dexie, { type EntityTable } from "dexie";
import type { API015Request, API015Result } from "../identity/contract.generated";

export const retention = 24 * 60 * 60_000;
export const automaticAttempts = 5;
export const leaseTime = 30_000;
export type Scope = { principal: string; organization?: string };
export const anonymous: Scope = { principal: "anonymous" };
export const scopeKey = ({ principal, organization }: Scope) => `${principal}:${organization ?? ""}`;
export type Draft = {
  id: string; scope: string; expires: number; values: Record<string, string>;
  source?: "device" | "unavailable"; observedAt?: string;
};
type Submission = { id: string; payload: API015Request };
type Retry = { id: string; attempts: number; due: number; attempted?: boolean; claim?: string; proofUntil?: number };
export type Entry = {
  id: string; scope: string; expires: number;
  state: "queued" | "synchronizing" | "received" | "failed" | "expired";
  reason?: "session" | "proof" | "retry" | "rejected";
};

const db = new Dexie("resqbridge-reporting") as Dexie & {
  drafts: EntityTable<Draft, "id">;
  submissions: EntityTable<Submission, "id">;
  sync: EntityTable<Entry, "id">;
  retries: EntityTable<Retry, "id">;
  receipts: EntityTable<{ id: string; receipt: API015Result }, "id">;
};
db.version(1).stores({ drafts: "id, &scope, expires", submissions: "id", sync: "id, scope, expires", retries: "id, due", receipts: "id" });

export async function saveDraft(scope: string, fields: Pick<Draft, "values" | "source" | "observedAt">) {
  await db.transaction("rw", db.drafts, async () => {
    const existing = await db.drafts.where("scope").equals(scope).first();
    if (existing && existing.expires <= Date.now()) return;
    await db.drafts.put({ id: existing?.id ?? crypto.randomUUID(), scope, expires: existing?.expires ?? Date.now() + retention, ...fields });
  });
}

export async function enqueue(scope: string, payload: Omit<API015Request, "client_uuid">) {
  return db.transaction("rw", db.drafts, db.submissions, db.sync, db.retries, async () => {
    const draft = await db.drafts.where("scope").equals(scope).first();
    if (!draft || draft.expires <= Date.now()) throw new Error("Draft unavailable");
    const { id, expires } = draft;
    await db.submissions.add({ id, payload: { ...payload, client_uuid: id } });
    await db.sync.add({ id, scope, expires, state: "queued" });
    await db.retries.add({ id, attempts: 0, due: Date.now() });
    await db.drafts.delete(id);
    return id;
  });
}

export async function snapshot(scope: string) {
  return db.transaction("r", db.drafts, db.sync, async () => ({
    draft: await db.drafts.where("scope").equals(scope).first(),
    entries: await db.sync.where("scope").equals(scope).toArray(),
  }));
}

export function receiptFor(id: string, scope: string) {
  return db.transaction("r", db.sync, db.receipts, async () => {
    const item = await db.sync.get(id);
    if (item?.scope === scope && item.state === "received" && item.expires > Date.now()) {
      return (await db.receipts.get(id))?.receipt;
    }
  });
}

export function expire() {
  return db.transaction("rw", [db.drafts, db.sync, db.submissions, db.retries, db.receipts], async () => {
    const now = Date.now();
    await db.drafts.where("expires").belowOrEqual(now).delete();
    for (const row of await db.sync.where("expires").belowOrEqual(now).toArray()) {
      await db.submissions.delete(row.id);
      await db.retries.delete(row.id);
      await db.receipts.delete(row.id);
      if (now >= row.expires + retention) await db.sync.delete(row.id);
      else if (row.state !== "expired") await db.sync.update(row.id, { state: "expired", reason: undefined });
    }
  });
}

export function discard(id: string, scope: string) {
  return db.transaction("rw", db.sync, db.submissions, db.retries, db.receipts, async () => {
    if ((await db.sync.get(id))?.scope !== scope) return;
    await db.sync.delete(id);
    await db.submissions.delete(id);
    await db.retries.delete(id);
    await db.receipts.delete(id);
  });
}

export function clearAccount(principal: string) {
  return db.transaction("rw", [db.drafts, db.sync, db.submissions, db.retries, db.receipts], async () => {
    await db.drafts.where("scope").startsWith(`${principal}:`).delete();
    for (const row of await db.sync.where("scope").startsWith(`${principal}:`).toArray()) {
      await db.sync.delete(row.id);
      await db.submissions.delete(row.id);
      await db.retries.delete(row.id);
      await db.receipts.delete(row.id);
    }
  });
}

export function claim(id: string, scope: string, proofAvailable: boolean) {
  return db.transaction("rw", db.sync, db.retries, db.submissions, async () => {
    const row = await db.sync.get(id);
    const retry = await db.retries.get(id);
    const payload = (await db.submissions.get(id))?.payload;
    const now = Date.now();
    if (row?.scope !== scope || !retry || !payload || row.expires <= now || retry.due > now ||
        !["queued", "synchronizing"].includes(row.state)) return;
    if (scope === scopeKey(anonymous) && retry.attempted && !proofAvailable) {
      if ((retry.proofUntil ?? 0) > now) return;
      await db.sync.update(id, { state: "failed", reason: "proof" });
      await db.submissions.delete(id);
      await db.retries.delete(id);
      return;
    }
    if (retry.attempts >= automaticAttempts) {
      await db.sync.update(id, { state: "failed", reason: "retry" });
      return;
    }
    const token = crypto.randomUUID();
    const attempts = retry.attempts + 1;
    await db.retries.update(id, { claim: token, due: now + leaseTime, attempts, attempted: true, proofUntil: now + leaseTime });
    await db.sync.update(id, { state: "synchronizing", reason: undefined });
    return { payload, token, attempts, expires: row.expires };
  });
}

export function finish(id: string, token: string, result: API015Result | Entry["reason"]) {
  return db.transaction("rw", db.sync, db.retries, db.submissions, db.receipts, async () => {
    const retry = await db.retries.get(id);
    const row = await db.sync.get(id);
    if (retry?.claim !== token || !row || row.expires <= Date.now()) return false;
    if (typeof result === "object") {
      await db.receipts.put({ id, receipt: result });
      await db.submissions.delete(id);
      await db.retries.delete(id);
      await db.sync.update(id, { state: "received", reason: undefined });
    } else {
      const automatic = result === "retry" && retry.attempts < automaticAttempts;
      await db.retries.update(id, { claim: undefined, due: automatic ? Date.now() + 1000 * 2 ** retry.attempts : 0,
        proofUntil: Date.now() + leaseTime });
      await db.sync.update(id, { state: automatic ? "queued" : "failed", reason: result });
    }
    return true;
  });
}

export function resume(id: string, scope: string) {
  return db.transaction("rw", db.sync, db.retries, async () => {
    const row = await db.sync.get(id);
    if (row?.scope !== scope || row.state !== "failed" || !["session", "retry"].includes(row.reason ?? "") || row.expires <= Date.now()) return;
    await db.retries.update(id, { due: 0, attempts: 0 });
    await db.sync.update(id, { state: "queued", reason: undefined });
  });
}
