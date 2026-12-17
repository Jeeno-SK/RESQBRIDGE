import { useEffect, useRef, useState } from "react";

import { IdentityError, requestIdentity } from "../identity/api";
import type { API013Result, API014Result } from "../identity/contract.generated";

type History = API013Result | API014Result;
type Operation = "API-013" | "API-014";

const labels = {
  en: { title: "Audit history", organization: "Audit organization", business: "Business events",
    security: "Security events", more: "More events", empty: "No events", error: "Could not load history" },
  ta: { title: "தணிக்கை வரலாறு", organization: "தணிக்கை நிறுவனம்", business: "செயல்பாட்டு நிகழ்வுகள்",
    security: "பாதுகாப்பு நிகழ்வுகள்", more: "மேலும் நிகழ்வுகள்", empty: "நிகழ்வுகள் இல்லை", error: "வரலாற்றை ஏற்ற முடியவில்லை" },
};

export function AuditHistory({ organizations, language, onExpired }: {
  organizations: string[];
  language: keyof typeof labels;
  onExpired: () => void;
}) {
  const text = labels[language];
  const [scope, setScope] = useState(organizations[0]);
  const [result, setResult] = useState<History>();
  const [operation, setOperation] = useState<Operation>("API-013");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(false);
  const controller = useRef<AbortController>(null);
  useEffect(() => () => controller.current?.abort(), []);

  async function load(nextOperation: Operation, cursor?: string) {
    const active = new AbortController();
    controller.current = active;
    setBusy(true);
    setError(false);
    if (!cursor) setResult(undefined);
    setOperation(nextOperation);
    try {
      const next = await requestIdentity<History>(nextOperation, { scope, cursor, signal: active.signal });
      if (active.signal.aborted) return;
      setResult(cursor && result ? { ...next, items: [...result.items, ...next.items] } : next);
    } catch (reason) {
      if (active.signal.aborted) return;
      setResult(undefined);
      if (reason instanceof IdentityError && reason.status === 401) onExpired();
      else setError(true);
    } finally {
      if (!active.signal.aborted) setBusy(false);
    }
  }

  return (
    <section aria-labelledby="audit-heading">
      <h3 id="audit-heading">{text.title}</h3>
      <label>{text.organization} <select disabled={busy} value={scope} onChange={(event) => {
        setScope(event.target.value);
        setResult(undefined);
        setError(false);
      }}>
        {organizations.map((id) => <option key={id} value={id}>{id}</option>)}
      </select></label>
      <button disabled={busy} onClick={() => void load("API-013")}>{text.business}</button>
      <button disabled={busy} onClick={() => void load("API-014")}>{text.security}</button>
      {error && <p role="alert">{text.error}</p>}
      {result?.items.length === 0 && <p>{text.empty}</p>}
      <ul>{result?.items.map((row) =>
        <li key={row.id}>{row.created_at} · {row.action} · {row.outcome} · {row.correlation_id}</li>,
      )}</ul>
      {result?.next_cursor && <button disabled={busy} onClick={() => {
        if (result.next_cursor) void load(operation, result.next_cursor);
      }}>{text.more}</button>}
    </section>
  );
}
