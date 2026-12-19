import { useEffect, useState, type FormEvent } from "react";
import { IdentityError, requestIdentity } from "../identity/api";
import type { API035Request, API035Result, API036Result } from "../identity/contract.generated";
import "./hazards.css";

const copy = {
  en: {
    title: "Scene hazards", simulation: "Simulation only. Human review required.",
    loading: "Loading hazards", empty: "No hazard observations recorded.", more: "Load more hazards",
    observed: "Observation time", source: "Evidence source", statement: "Hazard statement",
    report: "Linked witness report", none: "No witness report selected", add: "Record observation",
    correct: "Add correction", cancel: "Cancel correction", corrects: "Corrects observation",
    reported: "Reported", reviewed: "Reviewed", disputed: "Disputed", markReviewed: "Mark reviewed", markDisputed: "Mark disputed",
    refresh: "Refresh hazards", error: "The hazard request failed. Check the details and try again.",
    conflict: "The observation changed. Refresh and review the current record.", denied: "Sign in with dispatcher access to view hazards.",
  },
  ta: {
    title: "சம்பவ இட ஆபத்துகள்", simulation: "உருவகப்படுத்தல் மட்டும். மனித மதிப்பாய்வு தேவை.",
    loading: "ஆபத்துகள் ஏற்றப்படுகின்றன", empty: "ஆபத்துக் குறிப்புகள் இல்லை.", more: "மேலும் ஆபத்துகளை ஏற்று",
    observed: "கவனித்த நேரம்", source: "ஆதார மூலம்", statement: "ஆபத்து விவரம்",
    report: "இணைக்கப்பட்ட சாட்சி அறிக்கை", none: "சாட்சி அறிக்கை தேர்வு செய்யப்படவில்லை", add: "குறிப்பைப் பதிவு செய்",
    correct: "திருத்தத்தைச் சேர்", cancel: "திருத்தத்தை ரத்து செய்", corrects: "திருத்தப்படும் குறிப்பு",
    reported: "தெரிவிக்கப்பட்டது", reviewed: "மதிப்பாய்வு செய்யப்பட்டது", disputed: "முரண்பாடு உள்ளது",
    markReviewed: "மதிப்பாய்வைக் குறி", markDisputed: "முரண்பாட்டைக் குறி",
    refresh: "ஆபத்துகளைப் புதுப்பி", error: "கோரிக்கை தோல்வியடைந்தது. விவரங்களைச் சரிபார்த்து மீண்டும் முயலவும்.",
    conflict: "குறிப்பு மாறியுள்ளது. புதுப்பித்து தற்போதைய பதிவை மதிப்பாய்வு செய்யவும்.",
    denied: "ஆபத்துகளைக் காண ஒருங்கிணைப்பாளர் அனுமதியுடன் உள்நுழையவும்.",
  },
};

export function HazardList({ incidentId, scope, reports, language }: {
  incidentId: string; scope: string; reports: string[]; language: keyof typeof copy;
}) {
  const text = copy[language];
  const [rows, setRows] = useState<API036Result["items"]>();
  const [cursor, setCursor] = useState<string | null>(null);
  const [revision, setRevision] = useState(0);
  const [correction, setCorrection] = useState<API035Result>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<"error" | "denied" | "conflict">();

  function fetchPage(next?: string, signal?: AbortSignal) {
    return requestIdentity<API036Result>("API-036", {
      scope, signal, cursor: next, query: new URLSearchParams({ incident_id: incidentId }),
    });
  }

  function reportError(reason: unknown) {
    const status = reason instanceof IdentityError ? reason.status : 0;
    if ([401, 403, 404].includes(status)) {
      setRows([]);
      setCursor(null);
      setCorrection(undefined);
      setError("denied");
    } else setError([409, 412].includes(status) ? "conflict" : "error");
  }

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    void requestIdentity<API036Result>("API-036", {
      scope, signal, query: new URLSearchParams({ incident_id: incidentId }),
    }).then((result) => {
      if (!signal.aborted) { setRows(result.items); setCursor(result.next_cursor); }
    }).catch((reason: unknown) => {
      if (!signal.aborted) { setRows([]); reportError(reason); }
    });
    return () => controller.abort();
  }, [incidentId, scope, revision]);

  function refresh() {
    setError(undefined);
    setRows(undefined);
    setCursor(null);
    setRevision((value) => value + 1);
  }

  async function update(action: () => Promise<void>) {
    setBusy(true);
    setError(undefined);
    try { await action(); } catch (reason) { reportError(reason); }
    finally { setBusy(false); }
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    const observed = new Date(String(fields.get("observed_at")));
    const source = String(fields.get("source")).trim();
    const statement = String(fields.get("statement")).trim();
    const report = String(fields.get("report_id") ?? "");
    if (!source || !statement || !Number.isFinite(observed.getTime())) { setError("error"); return; }
    const payload: API035Request = {
      incident_id: incidentId, observed_at: observed.toISOString(), source, statement,
      ...(report ? { report_id: report } : {}),
      ...(correction ? { supersedes_id: correction.id } : {}),
    };
    void update(async () => {
      await requestIdentity("API-035", { method: "POST", scope, body: payload });
      form.reset();
      setCorrection(undefined);
      refresh();
    });
  }

  function review(item: API035Result, state: "reviewed" | "disputed") {
    if (item.version == null) return;
    void update(async () => {
      const result = await requestIdentity<API035Result>("API-037", { method: "PATCH", id: item.id, scope, version: item.version!, body: { state } });
      setRows((old) => old?.map((row) => row.id === item.id ? result : row));
    });
  }

  return <section className="hazard-panel" aria-labelledby="hazard-heading">
    <h5 id="hazard-heading">{text.title}</h5>
    <p>{text.simulation}</p>
    {error && <p role="alert">{text[error]}</p>}
    <button type="button" disabled={busy} onClick={refresh}>{text.refresh}</button>
    {!rows ? <p role="status">{text.loading}</p> : !rows.length && !error && <p>{text.empty}</p>}
    {!!rows?.length && <ul className="hazard-list">{rows.map((item) => {
      const state = item.state === "reviewed" || item.state === "disputed" ? item.state : "reported";
      return <li key={item.id} id={`hazard-${item.id}`}>
        <p><strong>{text[state]}</strong> <small>{item.id}</small></p>
        <p>{item.statement}</p>
        <dl>
          <dt>{text.source}</dt><dd>{item.source}</dd>
          {item.observed_at && <><dt>{text.observed}</dt><dd><time dateTime={item.observed_at}>{new Date(item.observed_at).toLocaleString(language)}</time></dd></>}
          {item.report_id && <><dt>{text.report}</dt><dd>{item.report_id}</dd></>}
          {item.supersedes_id && <><dt>{text.corrects}</dt><dd>{rows.some((row) => row.id === item.supersedes_id)
            ? <a href={`#hazard-${item.supersedes_id}`}>{item.supersedes_id}</a> : item.supersedes_id}</dd></>}
        </dl>
        {state === "reported" && <>
          <button type="button" disabled={busy} onClick={() => review(item, "reviewed")}>{text.markReviewed}</button>
          <button type="button" disabled={busy} onClick={() => review(item, "disputed")}>{text.markDisputed}</button>
        </>}
        <button type="button" disabled={busy} onClick={() => setCorrection(item)}>{text.correct}</button>
      </li>;
    })}</ul>}
    {cursor && <button type="button" disabled={busy} onClick={() => void update(async () => {
      const next = await fetchPage(cursor);
      setRows((old) => [...(old ?? []), ...next.items]);
      setCursor(next.next_cursor);
    })}>{text.more}</button>}
    <form key={correction?.id ?? "new"} onSubmit={submit}>
      <fieldset disabled={busy || !rows || error === "denied"}>
        <legend>{correction ? text.correct : text.add}</legend>
        {correction && <p>{text.corrects} {correction.id} <button type="button" onClick={() => setCorrection(undefined)}>{text.cancel}</button></p>}
        <label>{text.observed}<input name="observed_at" type="datetime-local" required /></label>
        <label>{text.source}<input name="source" defaultValue={correction?.source ?? ""} maxLength={120} required /></label>
        <label>{text.statement}<textarea name="statement" maxLength={4000} required /></label>
        <label>{text.report}<select name="report_id" defaultValue={reports.includes(correction?.report_id ?? "") ? correction?.report_id ?? "" : ""}>
          <option value="">{text.none}</option>{reports.map((id) => <option key={id} value={id}>{id}</option>)}
        </select></label>
        <button>{correction ? text.correct : text.add}</button>
      </fieldset>
    </form>
  </section>;
}
