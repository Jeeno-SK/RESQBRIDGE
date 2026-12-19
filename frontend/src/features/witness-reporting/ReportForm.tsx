import "./report.css";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { QueueStatus, offlineCopy } from "../offline-sync/QueueStatus";
import { enqueue, saveDraft } from "../offline-sync/storage";
import { newProof, offlineEnabled, useOfflineReport } from "../offline-sync/useOfflineReport";

import { IdentityError, requestIdentity } from "../identity/api";
import type { API005Result, API015Request, API015Result, API016Result, API017Result, API019Request } from "../identity/contract.generated";

const copy = {
  en: { title: "Witness report", description: "What did you observe?", estimate: "Estimated people affected",
    hazards: "Reported hazards", place: "Location or uncertainty", submit: "Submit report", waiting: "Submitting",
    draft: "Draft", accepted: "Server received. No dispatch confirmed.", local: "Keep this page open to retain anonymous receipt access.",
    failed: "The request could not be completed.", retry: "Retry unchanged submission", newReport: "New report",
    correction: "Correction", append: "Append correction", saved: "Correction saved", verify: "Check receipt",
    longitude: "Reported longitude", latitude: "Reported latitude", accuracy: "Accuracy in metres",
    rotate: "Replace receipt proof", rotated: "Receipt proof replaced" },
  ta: { longitude: "தீர்க்கரேகை", latitude: "அட்சரேகை", accuracy: "துல்லியம் (மீட்டர்)", title: "சாட்சி அறிக்கை", description: "நீங்கள் என்ன பார்த்தீர்கள்?", estimate: "பாதிக்கப்பட்டவர்களின் மதிப்பீடு",
    hazards: "தெரிவிக்கப்பட்ட ஆபத்துகள்", place: "இடம் அல்லது நிச்சயமின்மை", submit: "அறிக்கையை அனுப்பு", waiting: "அனுப்புகிறது",
    draft: "வரைவு", accepted: "சேவையகம் பெற்றது. உதவி அனுப்பப்பட்டது என உறுதி இல்லை.",
    local: "அடையாளமற்ற ரசீதை அணுக இந்தப் பக்கத்தைத் திறந்து வைக்கவும்.",
    failed: "கோரிக்கையை நிறைவேற்ற முடியவில்லை.", retry: "மாற்றமின்றி மீண்டும் அனுப்பு", newReport: "புதிய அறிக்கை",
    correction: "திருத்தம்", append: "திருத்தத்தைச் சேர்", saved: "திருத்தம் சேமிக்கப்பட்டது", verify: "ரசீதைச் சரிபார்",
    rotate: "ரசீது சான்றை மாற்று", rotated: "ரசீது சான்று மாற்றப்பட்டது" },
};

const imageCopy = {
  en: { file: "Synthetic image (PNG or JPEG, up to 1 MiB)", upload: "Attach image", attached: "Image attached" },
  ta: { file: "செயற்கைப் படம் (PNG அல்லது JPEG, 1 MiB வரை)", upload: "படத்தை இணை", attached: "படம் இணைக்கப்பட்டது" },
};
const groups = {
  en: { incident: "Incident details", location: "Location", hazards: "Hazards and observations", evidence: "Receipt and evidence", coordinates: "Enter coordinates manually" },
  ta: { incident: "சம்பவ விவரங்கள்", location: "இடம்", hazards: "ஆபத்துகள் மற்றும் கவனிப்புகள்", evidence: "ரசீது மற்றும் ஆதாரம்", coordinates: "ஆயத்தொலைவுகளை உள்ளிடவும்" },
};

const gpsCopy = {
  en: { use: "Use device location", pending: "Finding location…", fallback: "Device location unavailable. Enter coordinates or leave them blank." },
  ta: { use: "சாதன இருப்பிடத்தைப் பயன்படுத்து", pending: "இருப்பிடம் தேடப்படுகிறது…", fallback: "சாதன இருப்பிடம் கிடைக்கவில்லை. ஆயத்தொலைவுகளை உள்ளிடவும் அல்லது காலியாக விடவும்." },
};

export function ReportForm({ language }: { language: keyof typeof copy }) {
  const text = copy[language];
  const group = groups[language];
  const form = useRef<HTMLFormElement>(null);
  const pending = useRef<{ payload?: API015Request; proof?: string; queueId?: string }>(null);
  const correctionOperation = useRef<{ text: string; id: string }>(null);
  const gpsTime = useRef<string>(undefined);
  const [gps, setGps] = useState<"finding" | "device" | "unavailable">();
  const [receipt, setReceipt] = useState<API015Result>();
  const [correction, setCorrection] = useState("");
  const [busy, setBusy] = useState(false);
  const [retryable, setRetryable] = useState(false);
  const [error, setError] = useState(false);
  const [notice, setNotice] = useState<"saved" | "rotated" | "attached">();
  const restored = useRef<{ scope?: string; draft?: string }>({});
  const offline = useOfflineReport((confirmed, proof, id, explicit) => {
    if (receipt && !explicit) return;
    correctionOperation.current = null;
    setCorrection("");
    setNotice(undefined);
    pending.current = { proof, queueId: id };
    setReceipt(confirmed);
  });
  const offlineText = offlineCopy[language];

  useEffect(() => {
    if (!offlineEnabled || (restored.current.scope === offline.scope && restored.current.draft === offline.draft?.id)) return;
    const changedScope = restored.current.scope !== offline.scope;
    const oldDraft = restored.current.draft;
    restored.current = { scope: offline.scope, draft: offline.draft?.id };
    const fields = form.current?.elements;
    if (changedScope || (oldDraft && !offline.draft)) form.current?.reset();
    if (offline.draft && fields) {
      for (const [name, value] of Object.entries(offline.draft.values)) {
        const field = fields.namedItem(name);
        if (field instanceof HTMLInputElement || field instanceof HTMLTextAreaElement) field.value = value;
      }
    }
    gpsTime.current = offline.draft?.observedAt;
    setGps(offline.draft?.source);
    if (changedScope) {
      pending.current = null;
      setReceipt(undefined);
      setNotice(undefined);
      setCorrection("");
      correctionOperation.current = null;
    }
  }, [offline.scope, offline.draft]);

  function persist(fields: HTMLFormElement, source = gps) {
    if (!offlineEnabled || !offline.scope) return Promise.resolve();
    const values = Object.fromEntries(Array.from(fields.elements).flatMap((field) =>
      (field instanceof HTMLInputElement || field instanceof HTMLTextAreaElement) && field.name ? [[field.name, field.value]] : []));
    return saveDraft(offline.scope, { values, source: source === "finding" ? undefined : source, observedAt: gpsTime.current });
  }

  function deviceLocation() {
    setGps("finding");
    gpsTime.current = undefined;
    const failed = () => setGps("unavailable");
    if (!navigator.geolocation) { failed(); return; }
    navigator.geolocation.getCurrentPosition(({ coords, timestamp }) => {
      const { longitude, latitude, accuracy } = coords;
      if (!Number.isFinite(longitude) || Math.abs(longitude) > 180 ||
          !Number.isFinite(latitude) || Math.abs(latitude) > 90 ||
          !Number.isFinite(accuracy) || accuracy < 0 || Math.ceil(accuracy) > 99999999 ||
          !Number.isFinite(timestamp)) { failed(); return; }
      const fields = form.current?.elements;
      if (!fields) return;
      for (const [name, value] of Object.entries({ longitude, latitude, accuracy: Math.ceil(accuracy) })) {
        const field = fields.namedItem(name);
        if (field instanceof HTMLInputElement) field.value = String(value);
      }
      gpsTime.current = new Date(timestamp).toISOString();
      setGps("device");
      if (form.current) void persist(form.current, "device").catch(() => setError(true));
    }, failed, { enableHighAccuracy: true, maximumAge: 0, timeout: 8000 });
  }

  function editLocation(event: FormEvent<HTMLInputElement>) {
    if (gps === "device" && event.currentTarget.name !== "accuracy") {
      const accuracy = form.current?.elements.namedItem("accuracy");
      if (accuracy instanceof HTMLInputElement) accuracy.value = "";
    }
    if (gps === "device") setGps(undefined);
    gpsTime.current = undefined;
  }

  async function run(action: () => Promise<void>) {
    setError(false);
    setBusy(true);
    try { await action(); } catch (reason) {
      if (reason instanceof IdentityError && reason.status === 404 && receipt) {
        setReceipt(undefined);
        pending.current = null;
        setRetryable(false);
      }
      setError(true);
    } finally { setBusy(false); }
  }

  function send(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const element = event.currentTarget;
    const fields = new FormData(element);
    void run(async () => {
      if (!pending.current) {
        const estimate = String(fields.get("estimate") ?? "");
        const place = String(fields.get("place") ?? "").trim();
        const hazards = String(fields.get("hazards") ?? "").trim();
        const longitude = String(fields.get("longitude") ?? "");
        const latitude = String(fields.get("latitude") ?? "");
        const accuracy = String(fields.get("accuracy") ?? "");
        if (Boolean(longitude) !== Boolean(latitude) || (accuracy && !longitude)) throw new Error();
        const point: [number, number] | undefined = longitude && latitude
          ? [Number(longitude), Number(latitude)] : undefined;
        const payload: Omit<API015Request, "client_uuid"> = {
            description: String(fields.get("description")),
            language, source: point ? (gps === "device" ? "device" : "manual") : gps === "unavailable" ? "unavailable" : "unknown",
            ...(point ? { point } : {}),
            ...(gps === "device" && gpsTime.current ? { observed_at: gpsTime.current } : {}),
            ...(accuracy ? { accuracy_m: Number(accuracy) } : {}), ...(estimate ? { victim_estimate: Number(estimate) } : {}),
            ...(place ? { location_note: place } : {}), ...(hazards ? { hazards } : {}),
        };
        if (offlineEnabled && offline.scope) {
          await persist(element);
          await enqueue(offline.scope, payload);
          element.reset();
          gpsTime.current = undefined;
          setGps(undefined);
          offline.wake.current();
          return;
        }
        const session = await requestIdentity<API005Result>("API-005").catch((reason: unknown) => {
          if (reason instanceof IdentityError && reason.status === 401) return undefined;
          throw reason;
        });
        pending.current = {
          payload: { ...payload, client_uuid: crypto.randomUUID() },
          proof: session ? undefined : newProof(),
        };
      }
      const attempt = pending.current;
      try {
        const accepted = await requestIdentity<API015Result>("API-015", {
          method: "POST", body: attempt.payload, receiptProof: attempt.proof,
        });
        setReceipt(accepted);
        setRetryable(false);
      } catch (reason) {
        const retry = !(reason instanceof IdentityError) || reason.status >= 500 || reason.status === 429;
        if (!retry) pending.current = null;
        setRetryable(retry);
        throw reason;
      }
    });
  }

  function reset() {
    form.current?.reset();
    pending.current = null;
    correctionOperation.current = null;
    gpsTime.current = undefined;
    setGps(undefined);
    setCorrection("");
    setReceipt(undefined);
    setNotice(undefined);
    setRetryable(false);
    setError(false);
  }

  return <section className="witness-report card" aria-labelledby="report-heading">
    <header className="section-heading"><h2 id="report-heading">{text.title}</h2>{!receipt && <span className="state-pill">{offline.draft ? offlineText.draft : text.draft}</span>}</header>
    {receipt && <p className="receipt-notice">{text.accepted}</p>}
    {error && <p role="alert">{text.failed}</p>}
    <p>{text.local}</p>
    {offline.error && <p role="alert">{offlineText.storage}</p>}
    {offlineEnabled && <QueueStatus entries={offline.entries} language={language} connected={offline.connected}
      update={() => offline.wake.current()} onError={() => setError(true)} openReceipt={offline.openReceipt} canOpen={offline.canOpen}
      onDiscard={(id) => { offline.forgetProof(id); if (pending.current?.queueId === id) reset(); }} />}
    <form ref={form} onSubmit={send} hidden={!!receipt} onChange={(event) => {
      const field = event.target;
      const coordinate = field instanceof HTMLInputElement && ["longitude", "latitude", "accuracy"].includes(field.name);
      void persist(event.currentTarget, coordinate ? "finding" : gps).catch(() => setError(true));
    }}>
      <fieldset disabled={busy || !!receipt || !offline.identityReady || (offlineEnabled && !offline.scope && !offline.connected)} aria-busy={busy}>
        <div className="form-group" aria-labelledby="report-incident">
          <h3 id="report-incident">{group.incident}</h3>
          <label>{text.description}<textarea name="description" required maxLength={4000} readOnly={retryable} /></label>
          <label>{text.estimate}<input name="estimate" type="number" min={0} max={2147483647} readOnly={retryable} /></label>
        </div>
        <div className="form-group" aria-labelledby="report-location">
        <h3 id="report-location">{group.location}</h3>
        <label>{text.place}<textarea name="place" maxLength={4000} readOnly={retryable} /></label>
        <button className="button-secondary" type="button" disabled={retryable || gps === "finding"} onClick={deviceLocation}>{gps === "finding" ? gpsCopy[language].pending : gpsCopy[language].use}</button>
        {gps === "unavailable" && <p aria-live="polite">{gpsCopy[language].fallback}</p>}
        <div className="manual-coordinates">
        <p className="muted">{group.coordinates}</p>
        <div className="coordinate-fields">
          <label>{text.longitude}<input name="longitude" type="number" step="any" min={-180} max={180} readOnly={retryable || gps === "finding"} onChange={editLocation} /></label>
          <label>{text.latitude}<input name="latitude" type="number" step="any" min={-90} max={90} readOnly={retryable || gps === "finding"} onChange={editLocation} /></label>
          <label>{text.accuracy}<input name="accuracy" type="number" min={0} max={99999999} readOnly={retryable || gps === "finding"} onChange={editLocation} /></label>
        </div>
        </div>
        </div>
        <div className="form-group" aria-labelledby="report-hazards">
        <h3 id="report-hazards">{group.hazards}</h3>
        <label>{text.hazards}<textarea name="hazards" maxLength={4000} readOnly={retryable} /></label>
        </div>
        <div className="form-actions">
        <button disabled={gps === "finding"}>{busy ? text.waiting : offlineEnabled && !offline.connected ? offlineText.queue : retryable ? text.retry : text.submit}</button>
        {retryable && <button type="button" onClick={reset}>{text.newReport}</button>}
        </div>
      </fieldset>
    </form>
    {receipt && <fieldset disabled={busy}>
      <h3>{group.evidence}</h3>
      <p><code>{receipt.report_id}</code></p>
      {pending.current?.proof && <p className="muted">{text.local}</p>}
      <button onClick={() => void run(async () => {
        await requestIdentity<API016Result>("API-016", {
          method: "POST", id: receipt.report_id, receiptProof: pending.current?.proof,
        });
      })}>{text.verify}</button>
      {pending.current?.proof && <button onClick={() => void run(async () => {
        const replacement = newProof();
        await requestIdentity<API017Result>("API-017", {
          method: "POST", id: receipt.report_id, receiptProof: pending.current?.proof, replacementProof: replacement,
        });
        if (pending.current) pending.current.proof = replacement;
        offline.rotateProof(pending.current?.queueId, replacement);
        setNotice("rotated");
      })}>{text.rotate}</button>}
      <form onSubmit={(event) => {
        event.preventDefault();
        void run(async () => {
          if (correctionOperation.current?.text !== correction) {
            correctionOperation.current = { text: correction, id: crypto.randomUUID() };
          }
          await requestIdentity("API-018", {
            method: "POST", id: receipt.report_id, receiptProof: pending.current?.proof,
            body: { correction, operation_id: correctionOperation.current.id },
          });
          setCorrection("");
          correctionOperation.current = null;
          setNotice("saved");
        });
      }}>
        <label>{text.correction}<textarea value={correction} onChange={(event) => setCorrection(event.target.value)} maxLength={4000} required /></label>
        <button>{text.append}</button>
      </form>
      {!pending.current?.proof && <form onSubmit={(event) => {
        event.preventDefault();
        const upload = event.currentTarget;
        const file = new FormData(upload).get("image");
        void run(async () => {
          if (!(file instanceof File) || !file.size || file.size > 1024 * 1024) throw new Error();
          const mediaType = file.type;
          if (mediaType !== "image/png" && mediaType !== "image/jpeg") throw new Error();
          const bytes = new Uint8Array(await file.arrayBuffer());
          let binary = "";
          for (const byte of bytes) binary += String.fromCharCode(byte);
          const body: API019Request = { artifact: btoa(binary), media_type: mediaType };
          await requestIdentity("API-019", { method: "POST", id: receipt.report_id, body });
          upload.reset();
          setNotice("attached");
        });
      }}>
        <label>{imageCopy[language].file}<input name="image" type="file" accept="image/png,image/jpeg" required /></label>
        <button>{imageCopy[language].upload}</button>
      </form>}
      {notice && <p role="status" aria-label={notice === "attached" ? imageCopy[language].attached : undefined}>
        {notice === "attached" ? imageCopy[language].attached : text[notice]}
      </p>}
      <button onClick={reset}>{text.newReport}</button>
    </fieldset>}
  </section>;
}
