import "./communications.css";
import { useEffect, useId, useState, type FormEvent } from "react";
import { IdentityError, requestIdentity } from "../identity/api";
import type { API009Result, API055Result, API075Request, API075Result, API076Result } from "../identity/contract.generated";

type Sender = { incident: string; scope: string; decisions: API055Result["decisions"]; memberships: API009Result["items"] };

function errorText(error: unknown) {
  const status = error instanceof IdentityError ? error.status : 0;
  if (status === 401) return "Session expired. Sign in again.";
  if (status === 403 || status === 404) return "This simulated message or its recipient is unavailable to your account.";
  if (status === 409 || status === 412) return "The message or incident changed, or the action is unavailable. Refresh and try again.";
  if (status === 422) return "Check the selected decision and membership ID.";
  return "Unable to load or update the simulated message. Try again.";
}

export function Communications({ sender }: { sender?: Sender }) {
  const recipients = useId();
  const [selected, setSelected] = useState(() => {
    const params = new URLSearchParams(location.search);
    return params.get(sender ? `message-${sender.incident}` : "message") ?? "";
  });
  const [revision, setRevision] = useState(0);
  const [history, setHistory] = useState<API076Result>();
  const [version, setVersion] = useState<number>();
  const [error, setError] = useState("");
  const [writing, setWriting] = useState(false);
  const scope = sender?.scope;

  useEffect(() => {
    if (!selected) return;
    const controller = new AbortController();
    void requestIdentity<API076Result>("API-076", {
      id: selected, scope, signal: controller.signal,
      onHeaders: (headers) => {
        const match = /^"(\d+)"$/.exec(headers.get("ETag") ?? "");
        if (!controller.signal.aborted) setVersion(match ? Number(match[1]) : undefined);
      },
    }).then((result) => {
      if (!controller.signal.aborted) setHistory(result);
    }).catch((reason: unknown) => {
      if (!controller.signal.aborted) setError(errorText(reason));
    });
    return () => controller.abort();
  }, [scope, selected, revision]);

  function refresh() {
    setHistory(undefined);
    setVersion(undefined);
    setError("");
    setRevision((value) => value + 1);
  }

  function select(id: string) {
    const url = new URL(location.href);
    url.searchParams.set(sender ? `message-${sender.incident}` : "message", id);
    window.history.replaceState(null, "", url);
    setSelected(id);
    refresh();
  }

  async function write(action: () => Promise<void>) {
    setWriting(true);
    setError("");
    try {
      await action();
    } catch (reason) {
      if (reason instanceof IdentityError && [401, 403, 404].includes(reason.status)) {
        setHistory(undefined);
        setVersion(undefined);
      }
      setError(errorText(reason));
    } finally {
      setWriting(false);
    }
  }

  function queue(event: FormEvent<HTMLFormElement>, configuration: Sender) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const body: API075Request = {
      incident_id: configuration.incident,
      decision_id: String(values.get("decision")),
      recipient_id: String(values.get("recipient")).trim(),
      template: "incident_review",
    };
    void write(async () => {
      const message = await requestIdentity<API075Result>("API-075", { method: "POST", scope, body });
      select(message.id);
    });
  }

  const title = sender ? "Simulated incident communications" : "Simulated message access";
  return <section aria-label={title} className="communications card">
    <h4>{title}</h4>
    <fieldset disabled={writing}>
      {sender && (sender.decisions.length ? <form onSubmit={(event) => queue(event, sender)}>
        <label>Coordination decision<select name="decision" required>
          {sender.decisions.map((row) => <option value={row.id} key={row.id}>{row.decision}</option>)}
        </select></label>
        <label>Recipient membership ID<input name="recipient" required maxLength={36} list={sender.memberships.length ? recipients : undefined} /></label>
        {!!sender.memberships.length && <datalist id={recipients}>{sender.memberships.map(({ id, role, user_id }) =>
          <option key={id} value={id} label={`${role ?? ""} · ${user_id}`} />)}</datalist>}
        <button>Queue simulated message</button>
      </form> : <p>Record a coordination decision before queuing a message.</p>)}
      <form key={selected} onSubmit={(event) => {
        event.preventDefault();
        select(String(new FormData(event.currentTarget).get("message")).trim());
      }}>
        <label>Simulated message ID<input name="message" defaultValue={selected} required maxLength={36} /></label>
        <button>Open simulated message</button>
        {selected && <button type="button" onClick={refresh}>Refresh message</button>}
      </form>
      {error && <p role="alert">{error}</p>}
      {selected && !history && !error && <p role="status">Loading simulated message…</p>}
      {history && <>
        <p className="record-meta"><strong>Message status</strong> <span className="communication-state state-pill" data-state={history.state}>{history.state}</span></p>
        {history.acknowledged_at && <p>Recipient acknowledged <time dateTime={history.acknowledged_at}>{new Date(history.acknowledged_at).toLocaleString()}</time></p>}
        <h5>Simulated delivery attempts</h5>
        {history.items.length ? <ol className="record-timeline">{history.items.map((row) => <li key={row.id}>
          <strong>Attempt {row.attempt}</strong> · <span className="state-pill" data-state={row.outcome}>{row.outcome}</span>
          {row.created_at && <> · <time dateTime={row.created_at}>{new Date(row.created_at).toLocaleString()}</time></>}
          {row.error_code && <p>{row.error_code.replaceAll("_", " ")}</p>}
        </li>)}</ol> : <p>No delivery attempts recorded.</p>}
        {sender && history.state === "failed" && !history.retry_available && <p>No retry is available.</p>}
        {sender && history.retry_available && version !== undefined &&
          <button type="button" onClick={() => void write(async () => {
            await requestIdentity("API-077", { id: selected, scope, method: "POST", version });
            refresh();
          })}>Retry simulated delivery</button>}
        {!sender && history.state === "delivered" && version !== undefined &&
          <button type="button" onClick={() => void write(async () => {
            await requestIdentity("API-078", { id: selected, method: "POST", version });
            refresh();
          })}>Acknowledge simulated message</button>}
      </>}
    </fieldset>
  </section>;
}
