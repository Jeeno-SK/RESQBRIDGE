import { useEffect, useState, type FormEvent } from "react";
import { IdentityError, requestIdentity } from "../identity/api";
import type {
  API009Result, API021Result, API029Result, API030Result, API054Result, API055Result, API056Result, API057Request,
} from "../identity/contract.generated";
import { IncidentReview } from "../incident-reconciliation/IncidentReview";
import { HazardList } from "../hazard-intelligence/HazardList";
import { VictimPanel } from "../victim-management/VictimPanel";
import { Communications } from "../communications/Communications";
import { ResourceCoordination } from "../resource-coordination/ResourceCoordination";
import "./dispatch.css";

const states = ["new", "under_review", "verified", "coordinating", "resolved", "closed", "dismissed", "cancelled"];
const label = (state: string | null) => state?.replaceAll("_", " ") ?? "Unknown";
const date = (value: string) => new Date(value).toLocaleString();

async function readDetail(id: string, scope: string, signal?: AbortSignal) {
  const options = { id, scope, signal };
  const [incident, provenance, timeline, candidates] = await Promise.all([
    requestIdentity<API029Result>("API-029", options),
    requestIdentity<API056Result>("API-056", options),
    requestIdentity<API055Result>("API-055", options),
    requestIdentity<API030Result>("API-030", options),
  ]);
  const observation = provenance.resolution && await requestIdentity<API021Result>("API-021", {
    ...options, id: provenance.resolution.observation_id,
  });
  return { incident, provenance, timeline, candidates, observation };
}

function Location({ detail }: { detail: Awaited<ReturnType<typeof readDetail>> }) {
  const [hidden, setHidden] = useState<string[]>([]);
  const { observation, provenance } = detail;
  const layers = observation ? [
    { name: "Original", ...observation.original },
    { name: "Normalized", ...observation.normalized },
    ...(provenance.resolution ? [{ name: "Reviewed", ...provenance.resolution }] : []),
  ] : [];
  const points = layers.flatMap((row) => row.point ? [row.point] : []);
  if (!layers.length) return <p>No location resolution is attached.</p>;
  const xs = points.map(([x]) => x);
  const ys = points.map(([, y]) => y);
  const left = Math.min(...xs);
  const bottom = Math.min(...ys);
  const span = Math.max(Math.max(...xs) - left, Math.max(...ys) - bottom, 0.001);
  return <>
    {points.length > 0 && <div className="location-map" aria-hidden="true">
      {layers.map(({ name, point }, index) => point && !hidden.includes(name) &&
        <span className="dispatch-marker" key={name} style={{
          left: `${12 + 76 * (point[0] - left) / span}%`,
          top: `${88 - 76 * (point[1] - bottom) / span}%`,
        }}>{index + 1}</span>)}
    </div>}
    <ul className="dispatch-layers">{layers.map(({ name, point, accuracy_m, source }, index) => <li key={name}>
      <label><input type="checkbox" checked={!hidden.includes(name)} disabled={!point} onChange={() => {
        setHidden((rows) => rows.includes(name) ? rows.filter((row) => row !== name) : [...rows, name]);
      }} /> {index + 1}. {name}</label>
      <span>{point?.join(", ") ?? "Unknown coordinates"} · {accuracy_m == null ? "Unknown uncertainty" : `±${accuracy_m} m`} · {source}</span>
    </li>)}</ul>
    {provenance.resolution?.rationale && <p>Review rationale · {provenance.resolution.rationale}</p>}
  </>;
}

function message(error: unknown) {
  const status = error instanceof IdentityError ? error.status : 0;
  switch (status) {
    case 401: return "Session expired. Sign in again.";
    case 403: return "Dispatcher access is required for this organization.";
    case 404: return "This incident is unavailable.";
    case 409: return "The review conflicts with another operation. Refresh the record.";
    case 412: return "The incident changed. Refresh and review it before saving.";
    case 400:
    case 422: return "Check the search or decision fields and try again.";
    default: return "The request failed. Check the connection and retry.";
  }
}

export function DispatchCenter({ organization, language, membershipScope, memberships, onAccess, onLocation }: {
  organization: string;
  language: "en" | "ta";
  membershipScope: string;
  memberships: API009Result["items"];
  onAccess: (allowed: boolean) => void;
  onLocation: (target: { report: string; scope: string }) => void;
}) {
  const [scope, setScope] = useState(() => new URLSearchParams(location.search).get("dispatchOrg") ?? organization);
  const [filters, setFilters] = useState(new URLSearchParams());
  const [queue, setQueue] = useState<API054Result>();
  const [selected, setSelected] = useState(() => new URLSearchParams(location.search).get("dispatch") ?? "");
  const [detail, setDetail] = useState<Awaited<ReturnType<typeof readDetail>>>();
  const [queueError, setQueueError] = useState("");
  const [detailError, setDetailError] = useState("");
  const [revision, setRevision] = useState(0);
  const [busy, setBusy] = useState(false);
  const [operation, setOperation] = useState<API057Request>();
  const localMembers = membershipScope && membershipScope === scope
    ? memberships.filter(({ state, account_active }) => state === "active" && account_active !== false)
    : [];

  useEffect(() => {
    const controller = new AbortController();
    void requestIdentity<API054Result>("API-054", { scope, query: filters, signal: controller.signal })
      .then((result) => {
        if (controller.signal.aborted) return;
        setQueue(result);
        onAccess(true);
      }).catch((error: unknown) => {
        if (controller.signal.aborted) return;
        if (error instanceof IdentityError && [401, 403].includes(error.status)) {
          onAccess(false);
          setDetail(undefined);
        }
        setQueueError(message(error));
      });
    return () => controller.abort();
  }, [scope, filters, revision, onAccess]);

  useEffect(() => {
    if (!selected) return;
    const controller = new AbortController();
    void readDetail(selected, scope, controller.signal).then(setDetail).catch((error: unknown) => {
      if (!controller.signal.aborted) setDetailError(message(error));
    });
    return () => controller.abort();
  }, [selected, scope, revision]);

  function select(id: string) {
    const url = new URL(location.href);
    if (id) {
      url.searchParams.set("dispatch", id);
      if (scope) url.searchParams.set("dispatchOrg", scope);
    } else {
      url.searchParams.delete("dispatch");
      url.searchParams.delete("dispatchOrg");
    }
    history.replaceState(null, "", url);
    setDetail(undefined);
    setDetailError("");
    setOperation(undefined);
    if (id === selected) setRevision((value) => value + 1);
    setSelected(id);
  }

  function refresh() {
    setQueue(undefined);
    setQueueError("");
    setDetail(undefined);
    setDetailError("");
    setRevision((value) => value + 1);
  }

  async function save(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!detail || detail.incident.version == null) return;
    const values = new FormData(event.currentTarget);
    const decision = String(values.get("decision"));
    const rationale = String(values.get("rationale"));
    if (!decision.trim() || !rationale.trim()) {
      setDetailError("Enter a decision and rationale.");
      return;
    }
    const payload = operation?.decision === decision && operation.rationale === rationale
      ? operation : { decision, rationale, operation_id: crypto.randomUUID() };
    setOperation(payload);
    setBusy(true);
    setDetailError("");
    try {
      await requestIdentity("API-057", {
        method: "POST", id: detail.incident.id, scope, version: detail.incident.version, body: payload,
      });
      setOperation(undefined);
      refresh();
    } catch (error) {
      if (error instanceof IdentityError && [401, 403, 404].includes(error.status)) {
        setQueue(undefined);
        setQueueError(message(error));
        setDetail(undefined);
      }
      setDetailError(message(error));
    } finally {
      setBusy(false);
    }
  }

  return <section id="dispatch-center" className="dispatch-center card" aria-labelledby="dispatch-title">
    <header className="section-heading"><h3 id="dispatch-title">Dispatcher command center</h3></header>
    <fieldset disabled={busy}>
      <form className="dispatch-filters" onSubmit={(event) => {
        event.preventDefault();
        const fields = new FormData(event.currentTarget);
        const nextScope = String(fields.get("scope")).trim();
        if (nextScope !== scope) select("");
        setScope(nextScope);
        setQueue(undefined);
        setQueueError("");
        setFilters(new URLSearchParams({
          q: String(fields.get("q")), state: String(fields.get("state")), sort: String(fields.get("sort")),
        }));
      }}>
        <label>Incident ID<input name="q" type="search" maxLength={120} /></label>
        <label>Status<select name="state"><option value="">All statuses</option>
          {states.map((state) => <option key={state} value={state}>{label(state)}</option>)}</select></label>
        <label>Sort<select name="sort"><option value="newest">Newest first</option><option value="oldest">Oldest first</option></select></label>
        <label>Organization ID<input name="scope" defaultValue={scope} /></label>
        <button>Apply</button>
        <button className="button-secondary" type="button" onClick={refresh}>Refresh</button>
      </form>
      {queue && <dl className="dispatch-summary">
        <div><dt>Organization incidents</dt><dd>{Object.values(queue.counts).reduce((sum, count) => sum + count, 0)}</dd></div>
        {["new", "under_review", "coordinating"].map((state) =>
          <div key={state}><dt>{label(state)}</dt><dd>{queue.counts[state] ?? 0}</dd></div>)}
      </dl>}
      <div className="dispatch-grid">
        <nav aria-label="Incident queue">
          <h4>Incident queue</h4>
          {queueError ? <p role="alert">{queueError}</p> : !queue ? <p role="status">Loading incidents…</p>
            : !queue.items.length ? <p>No matching incidents.</p> : <ul className="dispatch-list">
              {queue.items.map((row) => <li key={row.id}>
                <button type="button" aria-current={selected === row.id} onClick={() => select(row.id)}>
                  <strong>{label(row.state)}</strong><time>{date(row.created_at)}</time><code>{row.id}</code>
                </button>
              </li>)}
            </ul>}
          {queue?.next_cursor && <button type="button" disabled={busy} onClick={async () => {
            setBusy(true);
            try {
              const next = await requestIdentity<API054Result>("API-054", { scope, query: filters, cursor: queue.next_cursor ?? undefined });
              setQueue({ ...next, items: [...queue.items, ...next.items] });
            } catch (error) {
              setQueueError(message(error));
              if (error instanceof IdentityError && [401, 403].includes(error.status)) {
                setQueue(undefined);
                select("");
              }
            } finally { setBusy(false); }
          }}>Load more</button>}
        </nav>
        <article>
          {detailError && <p role="alert">{detailError}</p>}
          {!selected && <div className="empty-state"><h4>Incident details</h4><p>Select an incident from the queue to review its evidence and coordination history.</p></div>}
          {selected && !detail && !detailError && <p role="status">Loading incident…</p>}
          {detail && <>
            <h4>Unified Incident Record</h4>
            <p className="record-meta"><strong className="state-pill">{label(detail.incident.state)}</strong><code>{detail.incident.id}</code></p>
            <div className="detail-links">
              <a href="#dispatch-evidence">Evidence</a>
              <a href="#dispatch-decisions">Decisions</a>
              <a href="#dispatch-messaging">Communications</a>
              <a href="#dispatch-resources">Resources</a>
            </div>
            <h5 id="dispatch-evidence">Location evidence</h5>
            <Location key={detail.incident.id} detail={detail} />
            {["m08", "stage3"].includes(import.meta.env.VITE_RESQ_RELEASE_PROFILE) && <HazardList
              key={`${scope}:${detail.incident.id}`} scope={scope} incidentId={detail.incident.id} language={language}
              reports={detail.provenance.report_links.filter((link) => !link.unlinked_at).map((link) => link.report_id)} />}
            {["m09", "stage3"].includes(import.meta.env.VITE_RESQ_RELEASE_PROFILE) && <VictimPanel
              key={`${scope}:${detail.incident.id}`} scope={scope} incidentId={detail.incident.id} language={language} />}
            <h5>Reported observations</h5>
            {detail.provenance.report_links.length ? <div className="dispatch-reports">
              {detail.provenance.report_links.map((row) => <section key={row.id}>
                <strong>{row.unlinked_at ? "Unlinked report" : "Linked report"}</strong>
                <p><code>{row.report_id}</code></p>
                <p>{row.provenance.observed_at ? date(row.provenance.observed_at) : "Unknown observation time"}</p>
                <p>{row.provenance.location_note || "No location note"}</p>
                <p>{row.provenance.hazards || "No hazards recorded"} · {row.provenance.victim_estimate ?? "Unknown"} estimated affected</p>
                <p>{row.provenance.point?.join(", ") ?? "Unknown coordinates"} · {row.provenance.source} · {row.provenance.accuracy_m == null ? "Unknown uncertainty" : `±${row.provenance.accuracy_m} m`}</p>
                <button type="button" className="button-secondary" onClick={() => onLocation({ report: row.report_id, scope })}>Review report location</button>
              </section>)}
            </div> : <p>No linked reports.</p>}
            <h5>Potential duplicate reports</h5>
            {!detail.candidates.items.length && <p>No potential matches.</p>}
            <ul>{detail.candidates.items.map((row) => <li key={row.id}>
              <code>{row.report_id}</code> · {label(row.state)} · {row.conflicts.length ? `Conflicts: ${row.conflicts.map(label).join(", ")}` : "No recorded conflicts"}
            </li>)}</ul>
            {detail.candidates.next_cursor && <p>Use the reconciliation workspace below to page through all matches.</p>}
            <h5>Incident history</h5>
            <ol>{detail.timeline.history.map((row) => <li key={row.id}>
              <time>{date(row.created_at)}</time> · {label(row.event_type)} · {row.rationale} · <code>{row.actor_id}</code>
            </li>)}</ol>
            <h5 id="dispatch-decisions">Simulated coordination decisions</h5>
            {detail.timeline.decisions.length ? <ol>{detail.timeline.decisions.map((row) => <li key={row.id}>
              <time>{date(row.created_at)}</time> · {row.decision} · {row.rationale} · <code>{row.actor_id}</code>
            </li>)}</ol> : <p>No decisions recorded.</p>}
            <form className="dispatch-decision" onSubmit={(event) => void save(event)}>
              <label>Decision<input name="decision" required maxLength={120} defaultValue={operation?.decision} /></label>
              <label>Rationale<textarea name="rationale" required maxLength={4000} defaultValue={operation?.rationale} /></label>
              <button>Record simulated decision</button>
            </form>
            <div id="dispatch-messaging"><Communications key={detail.incident.id} sender={{
              incident: detail.incident.id, scope, decisions: detail.timeline.decisions, memberships: localMembers,
            }} /></div>
            <div id="dispatch-resources"><ResourceCoordination key={`resources:${detail.incident.id}`} dispatcher={{
              incident: detail.incident.id, scope, decisions: detail.timeline.decisions, memberships: localMembers.filter(({ role }) => role === "responder"),
            }} /></div>
            <details>
              <summary>Incident reconciliation and lifecycle</summary>
              <IncidentReview key={detail.incident.id} language={language} initialId={detail.incident.id} initialScope={scope}
                onIncidentLoaded={(loaded) => {
                  if (loaded.id === detail.incident.id && loaded.version !== detail.incident.version) {
                    setRevision((value) => value + 1);
                  }
                }} />
            </details>
          </>}
        </article>
      </div>
    </fieldset>
  </section>;
}
