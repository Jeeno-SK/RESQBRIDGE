import { useEffect, useId, useState, type FormEvent } from "react";
import { IdentityError, requestIdentity } from "../identity/api";
import type { API038Request, API039Result, API040Request, API041Result, API092Result } from "../identity/contract.generated";
import { VictimHistory } from "./VictimHistory";
import "./victims.css";

const copy = {
  en: {
    title: "Synthetic victims", safety: "Simulation only. Use synthetic aliases and non-diagnostic observations.",
    loading: "Loading victim records", empty: "No synthetic victims recorded.", alias: "Synthetic alias", register: "Register victim",
    select: "Select a victim", victim: "Victim", more: "Load more victims", historyMore: "Load more observations",
    summary: "Handover preparation", observed: "Observation time", note: "Non-diagnostic observation", add: "Add observation",
    refresh: "Refresh victim records", invalid: "Check the alias or observation fields and try again.",
    denied: "This incident or victim is unavailable to your current session.", failed: "The request failed. Refresh the records before retrying.",
  },
  ta: {
    title: "உருவகப் பாதிக்கப்பட்டவர்கள்", safety: "உருவகப்படுத்தல் மட்டும். புனைபெயர்களையும் நோயறிதலற்ற கவனிப்புகளையும் பயன்படுத்தவும்.",
    loading: "பதிவுகள் ஏற்றப்படுகின்றன", empty: "பாதிக்கப்பட்டவர் பதிவுகள் இல்லை.", alias: "புனைபெயர்", register: "பாதிக்கப்பட்டவரைப் பதிவு செய்",
    select: "ஒருவரைத் தேர்ந்தெடுக்கவும்", victim: "பாதிக்கப்பட்டவர்", more: "மேலும் பதிவுகளை ஏற்று", historyMore: "மேலும் கவனிப்புகளை ஏற்று",
    summary: "ஒப்படைப்புக்கான தயாரிப்பு", observed: "கவனிப்பு நேரம்", note: "நோயறிதலற்ற கவனிப்பு", add: "கவனிப்பைச் சேர்",
    refresh: "பதிவுகளைப் புதுப்பி", invalid: "புனைபெயர் அல்லது கவனிப்பைச் சரிபார்த்து மீண்டும் முயலவும்.",
    denied: "தற்போதைய அமர்வில் இந்தப் பதிவை அணுக முடியாது.", failed: "கோரிக்கை தோல்வியடைந்தது. பதிவுகளைப் புதுப்பித்து மீண்டும் முயலவும்.",
  },
};

function readVictims(incidentId: string, scope?: string, cursor?: string, signal?: AbortSignal) {
  return requestIdentity<API092Result>("API-092", { scope, cursor, signal, query: new URLSearchParams({ incident_id: incidentId }) });
}

export function VictimPanel({ incidentId, scope, language }: {
  incidentId: string; scope?: string; language: keyof typeof copy;
}) {
  const heading = useId();
  const text = copy[language];
  const [victims, setVictims] = useState<API092Result>();
  const [selected, setSelected] = useState("");
  const [detail, setDetail] = useState<{ victim: API039Result; history: API041Result }>();
  const [version, setVersion] = useState(0);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<"denied" | "invalid" | "failed">();

  function fail(reason: unknown) {
    const status = reason instanceof IdentityError ? reason.status : 0;
    if ([401, 403, 404].includes(status)) {
      setVictims(undefined);
      setDetail(undefined);
      setSelected("");
      setError("denied");
    } else setError([400, 409, 422].includes(status) ? "invalid" : "failed");
  }

  useEffect(() => {
    const controller = new AbortController();
    void readVictims(incidentId, scope, undefined, controller.signal).then((result) => {
      if (!controller.signal.aborted) setVictims(result);
    }).catch((reason: unknown) => { if (!controller.signal.aborted) fail(reason); });
    return () => controller.abort();
  }, [incidentId, scope, version]);

  useEffect(() => {
    if (!selected) return;
    const controller = new AbortController();
    const options = { id: selected, scope, signal: controller.signal };
    void Promise.all([
      requestIdentity<API039Result>("API-039", options), requestIdentity<API041Result>("API-041", options),
    ]).then(([victim, history]) => {
      if (!controller.signal.aborted && victim.incident_id === incidentId) setDetail({ victim, history });
    }).catch((reason: unknown) => { if (!controller.signal.aborted) fail(reason); });
    return () => controller.abort();
  }, [incidentId, selected, scope, version]);

  function refresh() {
    setError(undefined);
    setDetail(undefined);
    setVersion((old) => old + 1);
  }

  async function act(action: () => Promise<void>) {
    setError(undefined);
    setBusy(true);
    try { await action(); } catch (reason) { fail(reason); }
    finally { setBusy(false); }
  }

  function register(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const body: API038Request = { incident_id: incidentId, alias: String(new FormData(form).get("alias")).trim() };
    if (!body.alias) { setError("invalid"); return; }
    void act(async () => {
      const row = await requestIdentity<API039Result>("API-038", { method: "POST", scope, body });
      form.reset();
      setVictims((old) => old && !old.next_cursor ? { ...old, items: [...old.items, row] } : old);
      setSelected(row.id);
      refresh();
    });
  }

  function append(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    const observed = new Date(String(fields.get("time")));
    const observation = String(fields.get("observation")).trim();
    if (!observation || !Number.isFinite(observed.getTime())) { setError("invalid"); return; }
    const body: API040Request = { incident_id: incidentId, observed_at: observed.toISOString(), observation };
    void act(async () => {
      await requestIdentity("API-040", { method: "POST", id: selected, scope, body });
      form.reset();
      refresh();
    });
  }

  return <section className="victim-panel" aria-labelledby={heading}>
    <h5 id={heading}>{text.title}</h5>
    <p>{text.safety}</p>
    <button type="button" disabled={busy} onClick={refresh}>{text.refresh}</button>
    {error && <p role="alert">{text[error]}</p>}
    {!victims && !error && <p role="status">{text.loading}</p>}
    {victims && <>
      <form onSubmit={register}>
        <label>{text.alias}<input name="alias" maxLength={120} required disabled={busy} /></label>
        <button disabled={busy}>{text.register}</button>
      </form>
      {!victims.items.length && <p>{text.empty}</p>}
      {!!victims.items.length && <label>{text.victim}<select value={selected} disabled={busy} onChange={(event) => {
        setSelected(event.target.value); setDetail(undefined); setError(undefined);
      }}>
        <option value="">{text.select}</option>
        {victims.items.map((row) => <option key={row.id} value={row.id}>{row.alias}</option>)}
        {detail && !victims.items.some((row) => row.id === detail.victim.id) &&
          <option value={detail.victim.id}>{detail.victim.alias}</option>}
      </select></label>}
      {victims.next_cursor && <button type="button" disabled={busy} onClick={() => void act(async () => {
        const next = await readVictims(incidentId, scope, victims.next_cursor ?? undefined);
        setVictims({ items: [...victims.items, ...next.items], next_cursor: next.next_cursor });
      })}>{text.more}</button>}
    </>}
    {detail?.victim.id === selected && <section aria-label={text.summary}>
      <h6>{text.summary} · {detail.victim.alias}</h6>
      <VictimHistory rows={detail.history.items} language={language} />
      {detail.history.next_cursor && <button type="button" disabled={busy} onClick={() => void act(async () => {
        const next = await requestIdentity<API041Result>("API-041", { id: selected, scope, cursor: detail.history.next_cursor ?? undefined });
        setDetail({ ...detail, history: { items: [...detail.history.items, ...next.items], next_cursor: next.next_cursor } });
      })}>{text.historyMore}</button>}
      <form key={selected} onSubmit={append}>
        <label>{text.observed}<input name="time" type="datetime-local" required disabled={busy} /></label>
        <label>{text.note}<textarea name="observation" maxLength={4000} required disabled={busy} /></label>
        <button disabled={busy}>{text.add}</button>
      </form>
    </section>}
  </section>;
}
