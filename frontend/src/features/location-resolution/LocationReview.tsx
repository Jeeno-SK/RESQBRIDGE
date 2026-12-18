import "./location.css";
import { useEffect, useState, type FormEvent } from "react";

import { IdentityError, requestIdentity } from "../identity/api";
import type { API020Request, API020Result, API021Result, API022Request, API022Result } from "../identity/contract.generated";

const labels = {
  en: {
    heading: "Location review", organization: "Review organization ID", report: "Report ID",
    observation: "Observation ID", normalize: "Normalize report location", load: "Load observation",
    original: "Original report", normalized: "Normalized observation", reviewed: "Reviewed location",
    unknown: "No coordinates", unknownAccuracy: "Accuracy unknown", reason: "Review rationale",
    resolve: "Save reviewed location", failed: "Location review could not be completed.",
    longitude: "Longitude", latitude: "Latitude", accuracy: "Accuracy (metres)",
    map: "Coordinate map", revision: "Revision", reviewer: "Reviewer ID", incomplete: "Leave coordinates blank if the location is unresolved.",
    source: { device: "Device", manual: "Manual", unknown: "Unknown", unavailable: "Unavailable" },
  },
  ta: {
    heading: "இருப்பிட மதிப்பாய்வு", organization: "நிறுவன அடையாளம்", report: "அறிக்கை அடையாளம்",
    observation: "கண்காணிப்பு அடையாளம்", normalize: "அறிக்கை இருப்பிடத்தைச் சீராக்கு", load: "கண்காணிப்பை ஏற்று",
    original: "அசல் அறிக்கை", normalized: "சீராக்கிய கண்காணிப்பு", reviewed: "மதிப்பாய்வு செய்த இருப்பிடம்",
    unknown: "ஆயத்தொலைவுகள் இல்லை", unknownAccuracy: "துல்லியம் தெரியவில்லை", reason: "மதிப்பாய்வுக்கான காரணம்",
    resolve: "மதிப்பாய்வு செய்த இருப்பிடத்தைச் சேமி", failed: "இருப்பிட மதிப்பாய்வை முடிக்க முடியவில்லை.",
    longitude: "தீர்க்கரேகை", latitude: "அட்சரேகை", accuracy: "துல்லியம் (மீட்டர்)",
    map: "ஆயத்தொலைவு வரைபடம்", revision: "திருத்தம்", reviewer: "மதிப்பாய்வாளர் அடையாளம்", incomplete: "இருப்பிடம் தீர்மானிக்கப்படவில்லை என்றால் ஆயத்தொலைவுகளைக் காலியாக விடவும்.",
    source: { device: "சாதனம்", manual: "கைமுறை", unknown: "தெரியவில்லை", unavailable: "கிடைக்கவில்லை" },
  },
};

function position(fields: FormData): Pick<API022Request, "point" | "accuracy_m"> {
  const longitude = String(fields.get("longitude"));
  const latitude = String(fields.get("latitude"));
  const accuracy = String(fields.get("accuracy"));
  if (!longitude && !latitude && !accuracy) return {};
  if (!longitude || !latitude) throw new Error("Both coordinates are required.");
  return {
    point: [Number(longitude), Number(latitude)],
    ...(accuracy ? { accuracy_m: Number(accuracy) } : {}),
  };
}

export function clearLocationReview(userId: string) {
  sessionStorage.removeItem(`location-review:${userId}`);
}

export function LocationReview({ language, userId, target, organization, onIncident }: {
  language: keyof typeof labels;
  userId: string;
  target?: { report: string; scope: string };
  organization?: string;
  onIncident: (target: { resolution: string; scope: string }) => void;
}) {
  const text = labels[language];
  const storageKey = `location-review:${userId}`;
  const [saved] = useState(() => {
    try {
      return JSON.parse(sessionStorage.getItem(storageKey) ?? "{}") as { id?: string; scope?: string };
    } catch {
      return {};
    }
  });
  const [scope, setScope] = useState(saved.scope ?? organization ?? "");
  const [report, setReport] = useState(target?.report ?? "");
  const [identifier, setIdentifier] = useState(saved.id ?? "");
  const [evidence, setEvidence] = useState<API021Result>();
  const [busy, setBusy] = useState(false);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    if (!target) return;
    setScope(target.scope);
    setReport(target.report);
    setEvidence(undefined);
    setIdentifier("");
    setFailed(false);
    sessionStorage.removeItem(storageKey);
  }, [target, storageKey]);

  useEffect(() => {
    if (!saved.id || target) return;
    const controller = new AbortController();
    setBusy(true);
    void requestIdentity<API021Result>("API-021", {
      id: saved.id, scope: saved.scope, signal: controller.signal,
    }).then(setEvidence).catch(() => {
      if (!controller.signal.aborted) {
        sessionStorage.removeItem(storageKey);
        setFailed(true);
      }
    }).finally(() => { if (!controller.signal.aborted) setBusy(false); });
    return () => controller.abort();
  }, [saved, storageKey, target]);

  async function load(id: string) {
    const result = await requestIdentity<API021Result>("API-021", { id, scope: scope.trim() });
    setEvidence(result);
    setIdentifier(result.id);
    sessionStorage.setItem(storageKey, JSON.stringify({ id: result.id, scope: scope.trim() }));
  }

  function submit(event: FormEvent<HTMLFormElement>, action: (fields: FormData) => Promise<void>) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    setBusy(true);
    setFailed(false);
    void action(fields).catch((error: unknown) => {
      if (error instanceof IdentityError && [401, 403, 404].includes(error.status)) {
        setEvidence(undefined);
        sessionStorage.removeItem(storageKey);
      }
      setFailed(true);
    }).finally(() => setBusy(false));
  }

  const layers = evidence ? [
    { label: text.original, location: evidence.original, color: "original" },
    { label: text.normalized, location: evidence.normalized, color: "normalized" },
    ...(evidence.reviewed ? [{ label: text.reviewed, location: evidence.reviewed, color: "reviewed" }] : []),
  ] : [];
  const points = layers.flatMap(({ location }) => location.point ? [location.point] : []);
  const [xMin, xMax, yMin, yMax] = points.length ? [
    Math.min(...points.map(([x]) => x)), Math.max(...points.map(([x]) => x)),
    Math.min(...points.map(([, y]) => y)), Math.max(...points.map(([, y]) => y)),
  ] : [0, 0, 0, 0];
  const span = Math.max(xMax - xMin, yMax - yMin, 0.001);
  const xCenter = (xMax + xMin) / 2;
  const yCenter = (yMax + yMin) / 2;

  return <section className="location-review" aria-labelledby="location-review-heading">
    <h3 id="location-review-heading">{text.heading}</h3>
    <fieldset disabled={busy}>
      <label>{text.organization}<input value={scope} onChange={(event) => {
        setScope(event.target.value);
        setEvidence(undefined);
        sessionStorage.removeItem(storageKey);
      }} /></label>
      <form className="form-row" onSubmit={(event) => submit(event, async (fields) => {
        setEvidence(undefined);
        const body: API020Request = { report_id: String(fields.get("report")).trim(), source: "report" };
        const row = await requestIdentity<API020Result>("API-020", { method: "POST", body, scope: scope.trim() });
        await load(row.id);
      })}>
        <label>{text.report}<input name="report" required value={report} onChange={(event) => setReport(event.target.value)} /></label>
        <button>{text.normalize}</button>
      </form>
      <form className="form-row" onSubmit={(event) => submit(event, async () => {
        setEvidence(undefined);
        await load(identifier.trim());
      })}>
        <label>{text.observation}<input value={identifier} onChange={(event) => setIdentifier(event.target.value)} required /></label>
        <button>{text.load}</button>
      </form>
      {failed && <p role="alert">{text.failed}</p>}
      {busy && <p className="muted" aria-live="polite">{language === "en" ? "Loading location evidence…" : "இடத் தகவல் ஏற்றப்படுகிறது…"}</p>}
      {evidence && <>
        <p>{text.report} <code>{evidence.report_id}</code></p>
        {points.length > 0 && <figure>
          <figcaption>{text.map} · {text.longitude} / {text.latitude}</figcaption>
          <div className="location-map" aria-hidden="true">
            {layers.map(({ location, color }) => location.point && <span key={color} className={`location-marker ${color}`}
              style={{ left: `${50 + 80 * (location.point[0] - xCenter) / span}%`, top: `${50 - 80 * (location.point[1] - yCenter) / span}%` }} />)}
          </div>
        </figure>}
        <dl className="location-layers">
          {layers.map(({ label, location, color }) => <div key={color}>
            <dt className={color}>{label}</dt>
            <dd>{location.point?.join(", ") ?? text.unknown}</dd>
            <dd>{text.source[location.source as keyof typeof text.source] ?? location.source} · {location.accuracy_m === null ? text.unknownAccuracy : `${location.accuracy_m} m`}</dd>
            {"note" in location && location.note && <dd>{location.note}</dd>}
          </div>)}
        </dl>
        {evidence.reviewed && <>
          <p>{text.revision} {evidence.reviewed.revision} · {evidence.reviewed.rationale}</p>
          <p>{text.reviewed} <code>{evidence.reviewed.id}</code></p>
          <p>{text.reviewer} <code>{evidence.reviewed.reviewer_id}</code></p>
          <button type="button" className="button-secondary"
            onClick={() => evidence.reviewed && onIncident({ resolution: evidence.reviewed.id, scope: scope.trim() })}>
            {language === "en" ? "Use reviewed location in an incident" : "மதிப்பாய்வு செய்த இடத்தைச் சம்பவத்தில் பயன்படுத்து"}
          </button>
        </>}
        <form key={evidence.id} onSubmit={(event) => submit(event, async (fields) => {
          const body: API022Request = { ...position(fields), rationale: String(fields.get("rationale")) };
          await requestIdentity<API022Result>("API-022", { method: "POST", id: evidence.id, scope: scope.trim(), body });
          await load(evidence.id);
        })}>
          <p>{text.incomplete}</p>
          <div className="location-coordinates">
            <label>{text.longitude}<input name="longitude" type="number" min="-180" max="180" step="any" /></label>
            <label>{text.latitude}<input name="latitude" type="number" min="-90" max="90" step="any" /></label>
            <label>{text.accuracy}<input name="accuracy" type="number" min="0" max="99999999.99" step="0.01" /></label>
          </div>
          <label>{text.reason}<textarea name="rationale" maxLength={4000} required /></label>
          <button>{text.resolve}</button>
        </form>
      </>}
    </fieldset>
  </section>;
}
