import "./incident.css";
import { useState, type FormEvent } from "react";

import { IdentityError, requestIdentity } from "../identity/api";
import type {
  API027Result, API028Result, API029Result, API030Result, API034Request,
} from "../identity/contract.generated";

const copy = {
  en: {
    title: "Incident reconciliation", org: "Incident organization ID", id: "Incident ID",
    browse: "Browse incidents", more: "Load more", load: "Open incident", create: "Create incident",
    resolution: "Reviewed location ID", anchors: "Linked reports", candidates: "Possible matches",
    choose: "Use report for link", report: "Link report ID", reason: "Link reason",
    link: "Link report", reverse: "Unlink", reverseReason: "Unlink reason", accept: "Accept match",
    decline: "Reject match", history: "Incident history", decisions: "Match review history",
    state: "Next state", change: "Change state", unknown: "Unknown", original: "Original location",
    inactive: "Unlinked", active: "Active", meters: "m", seconds: "s", distance: "Distance",
    elapsed: "Time difference", uncertainty: "Recorded uncertainty", conflicts: "Conflicts", window: "Candidate window",
    agreements: "Agreements", missing: "Missing", overlaps: "Uncertainty ranges overlap",
    separated: "Uncertainty ranges do not overlap", wait: "Request in progress",
    failed: "The incident request failed.", closed: "Closure requires a verified assignment check.",
    stale: "The record changed. Open it again before retrying.", manual: "Human review required",
    noRows: "No records to display.", expiry: "Sign in again to continue.",
    fields: { location_note: "Road or location note", hazards: "Reported hazards", victim_estimate: "Estimated people affected",
      coordinates: "Coordinates", timestamp: "Observation time" },
    states: { new: "New", under_review: "Under review", verified: "Verified", coordinating: "Coordinating",
      resolved: "Resolved", closed: "Closed", dismissed: "Dismissed", cancelled: "Cancelled",
      pending: "Pending", accepted: "Accepted", rejected: "Rejected" },
  },
  ta: {
    title: "சம்பவ அறிக்கைகளை ஒப்பிடுதல்", org: "சம்பவ நிறுவன அடையாளம்", id: "சம்பவ அடையாளம்",
    browse: "சம்பவங்களைக் காண்க", more: "மேலும் ஏற்று", load: "சம்பவத்தைத் திற", create: "சம்பவத்தை உருவாக்கு",
    resolution: "மதிப்பாய்வு செய்த இருப்பிட அடையாளம்", anchors: "இணைக்கப்பட்ட அறிக்கைகள்", candidates: "சாத்தியமான பொருத்தங்கள்",
    choose: "இணைக்க அறிக்கையைத் தேர்ந்தெடு", report: "இணைக்க வேண்டிய அறிக்கை அடையாளம்", reason: "இணைப்புக்கான காரணம்",
    link: "அறிக்கையை இணை", reverse: "இணைப்பை நீக்கு", reverseReason: "இணைப்பை நீக்குவதற்கான காரணம்",
    accept: "பொருத்தத்தை ஏற்றுக்கொள்", decline: "பொருத்தத்தை நிராகரி", history: "சம்பவ வரலாறு", decisions: "பொருத்த மதிப்பாய்வு வரலாறு",
    state: "அடுத்த நிலை", change: "நிலையை மாற்று", unknown: "தெரியவில்லை", original: "அசல் இருப்பிடம்",
    inactive: "இணைப்பு நீக்கப்பட்டது", active: "செயலில்", meters: "மீ", seconds: "வி", distance: "தூரம்",
    elapsed: "நேர வேறுபாடு", uncertainty: "பதிவு செய்த நிலையின்மை", conflicts: "முரண்பாடுகள்", window: "பொருத்த எல்லை",
    agreements: "ஒத்த தகவல்", missing: "விடுபட்டவை", overlaps: "நிலையின்மை எல்லைகள் ஒன்றுடன் ஒன்று சேர்கின்றன",
    separated: "நிலையின்மை எல்லைகள் ஒன்றுடன் ஒன்று சேரவில்லை", wait: "கோரிக்கை செயல்பாட்டில் உள்ளது",
    failed: "சம்பவக் கோரிக்கை தோல்வியடைந்தது.", closed: "மூடுவதற்கு ஒதுக்கீடுகளைச் சரிபார்க்க வேண்டும்.",
    stale: "பதிவு மாறியுள்ளது. மீண்டும் திறந்து முயலவும்.", manual: "மனித மதிப்பாய்வு தேவை",
    noRows: "காட்ட பதிவுகள் இல்லை.", expiry: "தொடர மீண்டும் உள்நுழையவும்.",
    fields: { location_note: "சாலை அல்லது இருப்பிடக் குறிப்பு", hazards: "தெரிவிக்கப்பட்ட ஆபத்துகள்", victim_estimate: "பாதிக்கப்பட்டோர் மதிப்பீடு",
      coordinates: "ஆயத்தொலைவுகள்", timestamp: "கண்காணிப்பு நேரம்" },
    states: { new: "புதியது", under_review: "மதிப்பாய்வில்", verified: "சரிபார்க்கப்பட்டது", coordinating: "ஒருங்கிணைப்பில்",
      resolved: "தீர்க்கப்பட்டது", closed: "மூடப்பட்டது", dismissed: "தள்ளுபடி", cancelled: "ரத்து",
      pending: "நிலுவையில்", accepted: "ஏற்கப்பட்டது", rejected: "நிராகரிக்கப்பட்டது" },
  },
};

type Transition = API034Request["state"];
const transitions: Record<Transition, Transition[]> = {
  new: ["under_review", "cancelled"], under_review: ["verified", "dismissed", "cancelled"],
  verified: ["coordinating", "resolved", "cancelled"], coordinating: ["resolved", "cancelled"],
  resolved: ["closed"], closed: [], dismissed: [], cancelled: [],
};

export function IncidentReview({ language, initialId = "", initialScope = "", initialResolution, onIncidentLoaded }: {
  language: keyof typeof copy; initialId?: string; initialScope?: string; initialResolution?: string;
  onIncidentLoaded?: (incident: API029Result) => void;
}) {
  const text = copy[language];
  const [scope, setScope] = useState(initialScope);
  const [id, setId] = useState(initialId);
  const [reportId, setReportId] = useState("");
  const [incident, setIncident] = useState<API029Result>();
  const [matches, setMatches] = useState<API030Result>({ items: [], next_cursor: null });
  const [index, setIndex] = useState<API028Result>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const status = (state: string | null) => text.states[state as keyof typeof text.states] ?? text.unknown;
  const fields = (keys: string[]) => keys.map((key) => text.fields[key as keyof typeof text.fields] ?? key).join(", ");

  function run(action: () => Promise<void>) {
    setBusy(true);
    setError("");
    void action().catch((reason: unknown) => {
      const code = reason instanceof IdentityError ? reason.status : 0;
      if (code === 401 || code === 403 || code === 404) {
        setIncident(undefined);
        setIndex(undefined);
        setMatches({ items: [], next_cursor: null });
      }
      setError(code === 412 ? text.stale : code === 401 ? text.expiry : text.failed);
    }).finally(() => setBusy(false));
  }

  function submit(event: FormEvent<HTMLFormElement>, action: (values: FormData) => Promise<void>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    run(async () => { await action(values); form.reset(); });
  }

  async function load(identifier: string) {
    const options = { id: identifier, scope: scope.trim() };
    const [detail, candidates] = await Promise.all([
      requestIdentity<API029Result>("API-029", options),
      requestIdentity<API030Result>("API-030", options),
    ]);
    setId(detail.id);
    setIncident(detail);
    setMatches(candidates);
    onIncidentLoaded?.(detail);
  }

  const state = incident?.state as Transition | undefined;
  const canLink = state === "new" || state === "under_review";
  const linked = new Set(incident?.report_links.filter((link) => link.unlinked_at === null).map((link) => link.report_id));
  return <section className="incident-review" aria-labelledby="incident-review-title">
    <h3 id="incident-review-title">{text.title}</h3>
    {error && <p role="alert">{error}</p>}
    <fieldset disabled={busy} aria-busy={busy}>
      <label>{text.org}<input value={scope} onChange={(event) => {
        setScope(event.target.value);
        setIndex(undefined);
        setIncident(undefined);
        setReportId("");
        setMatches({ items: [], next_cursor: null });
      }} /></label>
      <button type="button" onClick={() => run(async () => {
        setIndex(await requestIdentity<API028Result>("API-028", { scope: scope.trim() }));
      })}>{text.browse}</button>
      {index && <ul>{index.items.map((item) => <li key={item.id}>
        <button type="button" onClick={() => run(() => load(item.id))}>{item.id} · {status(item.state ?? null)}</button>
      </li>)}</ul>}
      {index?.next_cursor && <button type="button" onClick={() => run(async () => {
        const next = await requestIdentity<API028Result>("API-028", { scope: scope.trim(), cursor: index.next_cursor ?? undefined });
        setIndex({ items: [...index.items, ...next.items], next_cursor: next.next_cursor });
      })}>{text.more}</button>}
      <form onSubmit={(event) => submit(event, async (value) => {
        const resolution = String(value.get("resolution")).trim();
        const opened = await requestIdentity<API027Result>("API-027", {
          method: "POST", scope: scope.trim(), body: resolution ? { resolution_id: resolution } : {},
        });
        await load(opened.id);
      })}>
        <label>{text.resolution}<input name="resolution" defaultValue={initialResolution} /></label><button>{text.create}</button>
      </form>
      <form onSubmit={(event) => submit(event, () => load(id.trim()))}>
        <label>{text.id}<input value={id} onChange={(event) => setId(event.target.value)} required /></label>
        <button>{text.load}</button>
      </form>
      {incident && <>
        <p><strong>{status(incident.state ?? null)}</strong> · <code>{incident.id}</code></p>
        {incident.resolution && <p>{text.resolution} <code>{incident.resolution.id}</code></p>}
        {canLink && <form onSubmit={(event) => submit(event, async (form) => {
          await requestIdentity("API-032", { id: incident.id, scope: scope.trim(), method: "POST",
            body: { report_id: reportId.trim(), reason: String(form.get("reason")) },
          });
          setReportId("");
          await load(incident.id);
        })}>
          <label>{text.report}<input value={reportId} onChange={(event) => setReportId(event.target.value)} required /></label>
          <label>{text.reason}<textarea name="reason" maxLength={4000} required /></label><button>{text.link}</button>
        </form>}
        <h4>{text.candidates}</h4>
        {!matches.items.length && <p>{text.noRows}</p>}
        <ul className="incident-cards">{matches.items.map((candidate) => <li key={candidate.id}>
          <strong>{status(candidate.state)}</strong> · <code>{candidate.report_id}</code>
          <p>{text.manual} · {text.distance} {candidate.distance_m === null ? text.unknown : `${candidate.distance_m} ${text.meters}`} · {text.elapsed} {candidate.time_difference_s === null ? text.unknown : `${candidate.time_difference_s} ${text.seconds}`}</p>
          <p>{text.window} · {candidate.distance_limit_m} {text.meters} / {candidate.time_limit_s} {text.seconds}</p>
          <p>{text.uncertainty} {candidate.anchor_accuracy_m ?? text.unknown} / {candidate.report_accuracy_m ?? text.unknown} {text.meters}{candidate.uncertainty_overlap === null ? "" : ` · ${candidate.uncertainty_overlap ? text.overlaps : text.separated}`}</p>
          {candidate.agreements.length > 0 && <p>{text.agreements} · {fields(candidate.agreements)}</p>}
          {candidate.conflicts.length > 0 && <p>{text.conflicts} · {fields(candidate.conflicts)}</p>}
          {candidate.missing.length > 0 && <p>{text.missing} · {fields(candidate.missing)}</p>}
          {canLink && !linked.has(candidate.report_id) && candidate.state !== "rejected" &&
            <button type="button" onClick={() => setReportId(candidate.report_id)}>{text.choose}</button>}
          {canLink && candidate.state === "pending" && (["accepted", "rejected"] as const).map((decision) =>
            (decision === "rejected" || linked.has(candidate.report_id)) && <button key={decision} type="button" onClick={() => run(async () => {
              await requestIdentity("API-031", { id: candidate.id, method: "PATCH", scope: scope.trim(),
                version: candidate.version, body: { state: decision } });
              await load(incident.id);
            })}>{decision === "accepted" ? text.accept : text.decline}</button>)}
        </li>)}</ul>
        {matches.next_cursor && <button type="button" onClick={() => run(async () => {
          const next = await requestIdentity<API030Result>("API-030", { id: incident.id, scope: scope.trim(), cursor: matches.next_cursor ?? undefined });
          setMatches({ items: [...matches.items, ...next.items], next_cursor: next.next_cursor });
        })}>{text.more}</button>}
        <h4>{text.anchors}</h4>
        <ul className="incident-cards">{incident.report_links.map((link) => <li key={link.id}>
          <strong>{link.unlinked_at ? text.inactive : text.active}</strong> · <code>{link.report_id}</code>
          <p>{text.original} · {link.provenance.point?.join(", ") ?? text.unknown} · {link.provenance.source}</p>
          <p>{text.uncertainty} · {link.provenance.accuracy_m ?? text.unknown} {text.meters}</p>
          {link.provenance.location_note && <p>{text.fields.location_note} · {link.provenance.location_note}</p>}
          {link.provenance.hazards && <p>{text.fields.hazards} · {link.provenance.hazards}</p>}
          {link.provenance.victim_estimate !== null && <p>{text.fields.victim_estimate} · {link.provenance.victim_estimate}</p>}
          {state === "under_review" && !link.unlinked_at && <form onSubmit={(event) => submit(event, async (values) => {
            await requestIdentity("API-033", { id: link.id, scope: scope.trim(), method: "POST", version: link.version,
              body: { unlink_reason: String(values.get("reason")) } });
            await load(incident.id);
          })}><label>{text.reverseReason}<input name="reason" required maxLength={4000} /></label><button>{text.reverse}</button></form>}
        </li>)}</ul>
        {state && transitions[state].length > 0 && <form key={state} onSubmit={(event) => submit(event, async (values) => {
          const resolution = String(values.get("resolution")).trim();
          await requestIdentity("API-034", { id: incident.id, scope: scope.trim(), method: "PATCH", version: incident.version ?? undefined,
            body: { state: String(values.get("state")), ...(resolution ? { resolution_id: resolution } : {}) } });
          await load(incident.id);
        })}><label>{text.state}<select name="state">
          {transitions[state].map((next) => <option key={next} value={next}>{status(next)}</option>)}
        </select></label><label>{text.resolution}<input name="resolution" /></label><button>{text.change}</button></form>}
        {state === "resolved" && <p>{text.closed}</p>}
        <h4>{text.history}</h4>
        <ol>{incident.history.map((event) => <li key={event.id}>{event.rationale} · <code>{event.actor_id}</code></li>)}</ol>
        {incident.reconciliation_history.length > 0 && <>
          <h4>{text.decisions}</h4>
          <ol>{incident.reconciliation_history.map((entry) => <li key={entry.id}>{status(entry.state)} · <code>{entry.report_id}</code></li>)}</ol>
        </>}
      </>}
    </fieldset>
  </section>;
}
