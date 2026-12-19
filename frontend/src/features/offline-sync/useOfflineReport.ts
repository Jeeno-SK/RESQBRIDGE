import { useEffect, useRef, useState } from "react";
import { IdentityError, requestIdentity } from "../identity/api";
import type { API005Result, API015Result, API016Result } from "../identity/contract.generated";
import { anonymous, claim, clearAccount, expire, finish, receiptFor, scopeKey, snapshot, type Draft, type Entry, type Scope } from "./storage";

export const offlineEnabled = ["m05", "stage3"].includes(import.meta.env.VITE_RESQ_RELEASE_PROFILE) && window.location.protocol === "https:";
export const sessionEvent = "resqbridge-session-change";
const signOutEvent = "resqbridge-offline-signout";

export function newProof() {
  if (window.location.protocol !== "https:") throw new Error("Anonymous receipts require HTTPS.");
  const bytes = crypto.getRandomValues(new Uint8Array(32));
  return btoa(String.fromCharCode(...bytes)).replaceAll("+", "-").replaceAll("/", "_").replace(/=+$/, "");
}

export function offlineSessionChanged(signedOut?: string) {
  if (!offlineEnabled) return;
  if (signedOut) {
    window.dispatchEvent(new Event(signOutEvent));
    const channel = new BroadcastChannel(signOutEvent);
    channel.postMessage(null);
    channel.close();
    void clearAccount(signedOut).catch(() => window.dispatchEvent(new Event("resqbridge-offline-storage-error")));
  } else window.dispatchEvent(new Event(sessionEvent));
}

export function useOfflineReport(onReceived: (receipt: API015Result, proof?: string, id?: string, explicit?: boolean) => void) {
  const [scope, setScope] = useState<string>();
  const [draft, setDraft] = useState<Draft>();
  const [entries, setEntries] = useState<Entry[]>([]);
  const [error, setError] = useState(false);
  const [connected, setConnected] = useState(navigator.onLine);
  const [identityReady, setIdentityReady] = useState(!offlineEnabled);
  const activeScope = useRef<string>(undefined);
  const proofs = useRef(new Map<string, { proof: string; expires: number }>());
  const callback = useRef(onReceived);
  const wake = useRef<() => void>(() => undefined);
  useEffect(() => { callback.current = onReceived; }, [onReceived]);

  useEffect(() => {
    if (!offlineEnabled) return;
    let active = true;
    let running = false;
    let rerun = false;
    let refreshIdentity = true;
    let current: Scope = anonymous;
    const controller = new AbortController();
    const channel = new BroadcastChannel(signOutEvent);
    const storageError = () => setError(true);

    async function run() {
      if (!active) return;
      if (running) { rerun = true; return; }
      running = true;
      try {
        await expire();
        for (const [id, value] of proofs.current) {
          if (value.expires <= Date.now()) proofs.current.delete(id);
        }
        let authorized = false;
        let reachable = false;
        if (navigator.onLine) {
          refreshIdentity = false;
          try {
            const value = await requestIdentity<API005Result>("API-005", {
              signal: AbortSignal.any([controller.signal, AbortSignal.timeout(5000)]),
            });
            current = { principal: value.user_id, organization: value.organization_id };
            reachable = true;
            authorized = !!value.organization_id;
          } catch (reason) {
            if (reason instanceof IdentityError && reason.status === 401) {
              current = anonymous;
              reachable = true;
              authorized = true;
            }
          }
        }
        if (refreshIdentity && navigator.onLine) return;
        const key = scopeKey(current);
        const initial = await snapshot(key);
        if (!active) return;
        activeScope.current = current.principal === "anonymous" || current.organization ? key : undefined;
        setScope(activeScope.current);
        setIdentityReady(true);
        setDraft(initial.draft);
        setEntries(initial.entries);
        setConnected(reachable);
        if (!navigator.onLine || !authorized) return;
        for (const row of initial.entries) {
          if (!active || refreshIdentity) break;
          const existing = proofs.current.get(row.id)?.proof;
          const attempt = await claim(row.id, key, !!existing);
          if (!attempt) continue;
          const secret = current.principal === "anonymous" ? existing ?? newProof() : undefined;
          if (secret) proofs.current.set(row.id, { proof: secret, expires: attempt.expires });
          setEntries((await snapshot(key)).entries);
          if (!active || refreshIdentity || attempt.expires <= Date.now()) break;
          let result: API015Result | Entry["reason"];
          try {
            result = await requestIdentity<API015Result>("API-015", {
              method: "POST", body: attempt.payload, receiptProof: secret,
              scope: current.organization, replayPrincipal: current.principal,
              signal: AbortSignal.any([controller.signal, AbortSignal.timeout(Math.min(15_000, attempt.expires - Date.now()))]),
            });
            if (result.receipt_state !== "server_received" || !result.report_id) result = "retry";
          } catch (reason) {
            result = reason instanceof IdentityError && [401, 403].includes(reason.status) ? "session"
              : reason instanceof IdentityError && reason.status < 500 && reason.status !== 429 ? "rejected" : "retry";
          }
          if (await finish(row.id, attempt.token, result) && typeof result === "object" && active && !refreshIdentity) {
            callback.current(result, secret, row.id);
          }
        }
        if (active) setEntries((await snapshot(key)).entries);
      } catch { if (active) setError(true); }
      finally {
        running = false;
        if (rerun && active) { rerun = false; void run(); }
      }
    }

    const refresh = () => { refreshIdentity = true; void run(); };
    const identityChanged = () => {
      activeScope.current = undefined;
      setIdentityReady(false);
      setScope(undefined);
      setDraft(undefined);
      setEntries([]);
      refresh();
    };
    const signedOut = () => {
      current = anonymous;
      identityChanged();
    };
    channel.addEventListener("message", signedOut);
    wake.current = () => { void run(); };
    window.addEventListener(sessionEvent, identityChanged);
    window.addEventListener(signOutEvent, signedOut);
    window.addEventListener("online", refresh);
    window.addEventListener("offline", refresh);
    window.addEventListener("resqbridge-offline-storage-error", storageError);
    const timer = window.setInterval(() => void run(), 2000);
    void run();
    return () => {
      active = false;
      controller.abort();
      channel.close();
      clearInterval(timer);
      window.removeEventListener(sessionEvent, identityChanged);
      window.removeEventListener(signOutEvent, signedOut);
      window.removeEventListener("online", refresh);
      window.removeEventListener("offline", refresh);
      window.removeEventListener("resqbridge-offline-storage-error", storageError);
    };
  }, []);

  async function openReceipt(id: string) {
    if (!scope) throw new Error();
    const receipt = await receiptFor(id, scope);
    const proof = proofs.current.get(id)?.proof;
    if (!receipt || (scope === scopeKey(anonymous) && !proof)) throw new Error();
    const verified = await requestIdentity<API016Result>("API-016", {
      method: "POST", id: receipt.report_id, receiptProof: proof,
    });
    if (activeScope.current === scope) callback.current(verified, proof, id, true);
  }

  function rotateProof(id: string | undefined, proof: string) {
    const saved = id && proofs.current.get(id);
    if (id && saved) proofs.current.set(id, { ...saved, proof });
  }

  return { scope, draft, entries, error, connected, identityReady, wake, openReceipt, rotateProof,
    forgetProof: (id: string) => proofs.current.delete(id),
    canOpen: (id: string) => scope !== scopeKey(anonymous) || proofs.current.has(id) };
}
