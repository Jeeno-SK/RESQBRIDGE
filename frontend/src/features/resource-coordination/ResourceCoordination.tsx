import { useEffect, useId, useState, type FormEvent } from "react";
import { VictimPanel } from "../victim-management/VictimPanel";
import { IdentityError, requestIdentity } from "../identity/api";
import type {
  API009Result, API055Result, API059Result, API061Result, API063Result, API091Result,
} from "../identity/contract.generated";
import "./resources.css";

const label = (state: string | null) => state?.replaceAll("_", " ") ?? "Unknown";
const problem = (error: unknown) => {
  const status = error instanceof IdentityError ? error.status : 0;
  if (status === 401) return "Session expired. Sign in again.";
  if (status === 403 || status === 404) return "This resource or assignment is unavailable to your account.";
  if (status === 409 || status === 412) return "The resource or assignment changed, or this action is unavailable. Review the current state.";
  if (status === 422) return "Check the resource and responder identifiers.";
  return "The request failed. Check the connection and retry.";
};

type Dispatcher = { incident: string; scope: string; decisions: API055Result["decisions"]; memberships: API009Result["items"] };

function History({ rows }: { rows: API061Result["items"] }) {
  if (!rows.length) return <p>No status history recorded.</p>;
  return <ol className="record-timeline">{rows.map((row) => <li key={row.id}>
    {row.reason} · {row.prior_state ? `${label(row.prior_state)} → ` : ""}{label(row.state ?? null)}
    {row.created_at && <> · <time dateTime={row.created_at}>{new Date(row.created_at).toLocaleString()}</time></>}
    {row.actor_id && <> · Actor <code>{row.actor_id}</code></>}
  </li>)}</ol>;
}

export function ResourceCoordination({ dispatcher, userId, language = "en" }: {
  dispatcher?: Dispatcher; userId?: string; language?: "en" | "ta";
}) {
  const responders = useId();
  const scope = dispatcher?.scope;
  const storageKey = dispatcher ? `assignment-${dispatcher.incident}` : "assignment";
  const [selected, setSelected] = useState(() => new URLSearchParams(location.search).get(storageKey) ?? "");
  const [detail, setDetail] = useState<API091Result>();
  const [inventory, setInventory] = useState<API059Result>();
  const [history, setHistory] = useState<API061Result>();
  const [resource, setResource] = useState("");
  const [revision, setRevision] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [inventoryError, setInventoryError] = useState("");
  const [assignmentError, setAssignmentError] = useState("");

  useEffect(() => {
    if (!dispatcher) return;
    const controller = new AbortController();
    void requestIdentity<API059Result>("API-059", { scope, signal: controller.signal })
      .then((result) => { if (!controller.signal.aborted) setInventory(result); })
      .catch((reason: unknown) => { if (!controller.signal.aborted) setInventoryError(problem(reason)); });
    return () => controller.abort();
  }, [dispatcher, scope, revision]);

  useEffect(() => {
    if (!selected) return;
    const controller = new AbortController();
    void requestIdentity<API091Result>("API-091", { id: selected, scope, signal: controller.signal })
      .then((result) => { if (!controller.signal.aborted) setDetail(result); })
      .catch((reason: unknown) => { if (!controller.signal.aborted) setAssignmentError(problem(reason)); });
    return () => controller.abort();
  }, [selected, scope, revision]);

  useEffect(() => {
    if (!resource) return;
    const controller = new AbortController();
    void requestIdentity<API061Result>("API-061", { id: resource, scope, signal: controller.signal })
      .then((result) => { if (!controller.signal.aborted) setHistory(result); })
      .catch((reason: unknown) => { if (!controller.signal.aborted) setInventoryError(problem(reason)); });
    return () => controller.abort();
  }, [resource, scope, revision]);

  function refresh() {
    setDetail(undefined);
    setInventoryError("");
    setAssignmentError("");
    setRevision((value) => value + 1);
  }

  function select(id: string) {
    const url = new URL(location.href);
    url.searchParams.set(storageKey, id);
    window.history.replaceState(null, "", url);
    setSelected(id);
    refresh();
  }

  async function act(action: () => Promise<void>) {
    setBusy(true);
    setError("");
    try {
      await action();
    } catch (reason) {
      if (reason instanceof IdentityError && [401, 403, 404].includes(reason.status)) {
        setDetail(undefined);
        setHistory(undefined);
        setInventory(undefined);
      }
      setError(problem(reason));
      refresh();
    } finally {
      setBusy(false);
    }
  }

  function submit(event: FormEvent<HTMLFormElement>, action: (values: FormData) => Promise<void>) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    void act(() => action(values));
  }

  const title = dispatcher ? "Simulated resource coordination" : "Simulated assignment access";
  return <section aria-label={title} className="resources card">
    <h4>{title}</h4>
    {error && <p role="alert">{error}</p>}
    <fieldset disabled={busy} aria-busy={busy}>
      {dispatcher && <>
        <form onSubmit={(event) => submit(event, async (fields) => {
          await requestIdentity("API-058", {
            scope, method: "POST", body: { code: String(fields.get("code")), category: String(fields.get("category")) },
          });
          refresh();
        })}>
          <label>Resource code<input name="code" maxLength={120} required /></label>
          <label>Resource category<input name="category" maxLength={120} defaultValue="ambulance" required /></label>
          <button>Register simulated resource</button>
        </form>
        {inventoryError && <p role="alert">{inventoryError}</p>}
        {!inventory && !inventoryError && <p role="status">Loading simulated resources…</p>}
        {inventory && !inventory.items.length && <p>No simulated resources registered.</p>}
        {inventory && <ul className="resource-inventory">{inventory.items.map((row) => <li key={row.id}>
          <p className="record-meta"><strong>{row.code}</strong><span>{row.category}</span></p>
          <p className="record-meta"><span className="state-pill">{label(row.state ?? null)}</span>
            <span className="state-pill" data-state={row.available_for_reservation ? "available" : "unavailable"}>
              {row.available_for_reservation ? "Available to reserve" : "Unavailable to reserve"}
            </span></p>
          <div className="resource-actions">
            <button type="button" onClick={() => { setHistory(undefined); setResource(row.id); refresh(); }}>History for {row.code}</button>
            {row.version != null && <button type="button" onClick={() => void act(async () => {
              await requestIdentity("API-060", {
                method: "PATCH", id: row.id, scope, version: row.version ?? undefined,
                body: { state: row.state === "available" ? "offline" : "available" },
              });
              refresh();
            })}>Set {row.code} {row.state === "available" ? "offline" : "available"}</button>}
            {row.active_assignment_id && <button type="button" onClick={() => select(row.active_assignment_id!)}>Open active assignment for {row.code}</button>}
          </div>
        </li>)}</ul>}
        {inventory?.next_cursor && <button type="button" onClick={() => void act(async () => {
          const next = await requestIdentity<API059Result>("API-059", { scope, cursor: inventory.next_cursor ?? undefined });
          setInventory({ ...next, items: [...inventory.items, ...next.items] });
        })}>Load more resources</button>}
        {resource && <section aria-label="Resource status history">
          <h5>Resource status history</h5>
          {history ? <History rows={history.items} /> : !inventoryError && <p role="status">Loading history…</p>}
          {history?.next_cursor && <button type="button" onClick={() => void act(async () => {
            const next = await requestIdentity<API061Result>("API-061", { scope, id: resource, cursor: history.next_cursor ?? undefined });
            setHistory({ ...next, items: [...history.items, ...next.items] });
          })}>Load more history</button>}
        </section>}
        {dispatcher.decisions.length > 0 && inventory?.items.some((row) => row.available_for_reservation)
          ? <form onSubmit={(event) => submit(event, async (fields) => {
            const row = await requestIdentity<API063Result>("API-062", {
              method: "POST", scope, body: {
                resource_id: String(fields.get("resource")), decision_id: String(fields.get("decision")),
                responder_id: String(fields.get("responder")).trim(),
              },
            });
            select(row.id);
          })}>
            <label>Resource<select name="resource" required>
              {inventory.items.filter((row) => row.available_for_reservation).map((row) => <option key={row.id} value={row.id}>{row.code}</option>)}
            </select></label>
            <label>Reviewed decision<select name="decision" required>
              {dispatcher.decisions.map((row) => <option key={row.id} value={row.id}>{row.decision}</option>)}
            </select></label>
            <label>Responder membership ID<input name="responder" maxLength={36} required list={dispatcher.memberships.length ? responders : undefined} /></label>
            {!!dispatcher.memberships.length && <datalist id={responders}>{dispatcher.memberships.map(({ id, user_id }) =>
              <option key={id} value={id} label={user_id} />)}</datalist>}
            <button>Propose simulated assignment</button>
          </form>
          : <p>A reviewed decision and an available resource are needed to propose an assignment.</p>}
      </>}
      <form key={selected} onSubmit={(event) => submit(event, async (fields) => select(String(fields.get("assignment")).trim()))}>
        <label>Simulated assignment ID<input name="assignment" maxLength={36} defaultValue={selected} required /></label>
        <button>Open simulated assignment</button>
        {selected && <button type="button" onClick={refresh}>Refresh assignment</button>}
      </form>
      {assignmentError && <p role="alert">{assignmentError}</p>}
      {selected && !detail && !assignmentError && <p role="status">Loading assignment…</p>}
      {detail && <>
        <p className="record-meta"><strong>Assignment status</strong> <span className="assignment-status state-pill" data-state={detail.state}>{label(detail.state ?? null)}</span></p>
        {detail.state && ["proposed", "reserved", "accepted", "active", "completed"].includes(detail.state) &&
          <ol className="assignment-progress" aria-label="Assignment progress">
            {["proposed", "reserved", "accepted", "active", "completed"].map((step) =>
              <li key={step} aria-current={step === detail.state ? "step" : undefined}>{label(step)}</li>)}
          </ol>}
        {detail.accepted_by && <p>Accepted by <code>{detail.accepted_by}</code> · <time>{new Date(detail.accepted_at ?? "").toLocaleString()}</time></p>}
        {detail.version != null && detail.allowed_states.map((state) =>
          <button key={state} type="button" onClick={() => void act(async () => {
            await requestIdentity("API-063", { method: "PATCH", id: detail.id, scope, version: detail.version ?? undefined, body: { state } });
            refresh();
          })}>{
            ({ reserved: "Reserve resource", accepted: "Accept assignment", active: "Start assignment", completed: "Complete assignment",
              declined: "Decline assignment", cancelled: "Cancel assignment" } as Record<string, string>)[state]
          }</button>
        )}
        <h5>Assignment history</h5>
        <History rows={detail.history} />
        {["m09", "stage3"].includes(import.meta.env.VITE_RESQ_RELEASE_PROFILE) && !dispatcher && detail.incident_id &&
          detail.accepted_by === userId && (detail.state === "accepted" || detail.state === "active") &&
          <VictimPanel key={detail.id} incidentId={detail.incident_id} language={language} />}
      </>}
    </fieldset>
  </section>;
}
