import { useEffect, useState, type FormEvent } from "react";
import { IdentityError, requestIdentity } from "../identity/api";
import type { API043Result, API044Result, API045Request, API046Request, API093Result } from "../identity/contract.generated";
import "./guidance.css";

const actions = {
  draft: ["approved", "rejected"], approved: ["published"], published: ["withdrawn"],
} as const;
const verbs = { approved: "Approve", rejected: "Reject", published: "Publish", withdrawn: "Withdraw" };

export function GuidanceAdmin({ scope }: { scope: string }) {
  const [articles, setArticles] = useState<API093Result>();
  const [versions, setVersions] = useState<API043Result>();
  const [selected, setSelected] = useState("");
  const [revision, setRevision] = useState(0);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function failure(reason: unknown) {
    const status = reason instanceof IdentityError ? reason.status : 0;
    if (status === 401 || status === 403) {
      setArticles(undefined);
      setVersions(undefined);
      setError("An active administrator membership is required.");
    } else setError(status === 412 ? "The version changed. Refresh review history before trying again." : "The request failed. Check the fields and refresh review history.");
  }

  useEffect(() => {
    const controller = new AbortController();
    const options = { scope, signal: controller.signal };
    void Promise.all([requestIdentity<API093Result>("API-093", options), requestIdentity<API043Result>("API-043", options)])
      .then(([articles, versions]) => {
        if (!controller.signal.aborted) { setArticles(articles); setVersions(versions); }
      }).catch((reason: unknown) => { if (!controller.signal.aborted) failure(reason); });
    return () => controller.abort();
  }, [scope, revision]);

  function refresh() { setError(""); setRevision((old) => old + 1); }

  async function run(action: () => Promise<void>) {
    setBusy(true);
    setError("");
    try { await action(); } catch (reason) { failure(reason); }
    finally { setBusy(false); }
  }

  function submit(event: FormEvent<HTMLFormElement>, write: (fields: FormData) => Promise<void>) {
    event.preventDefault();
    const form = event.currentTarget;
    const fields = new FormData(form);
    void run(async () => { await write(fields); form.reset(); refresh(); });
  }

  return <section className="guidance-admin" aria-label="Guidance publication">
    <h3>Guidance publication</h3>
    <p>Use non-operational synthetic text in the demo. Review each language separately before publishing.</p>
    <button type="button" disabled={busy} onClick={refresh}>Refresh review history</button>
    {error && <p role="alert">{error}</p>}
    {articles && <>
      <form onSubmit={(event) => submit(event, async (fields) => {
        const row = await requestIdentity<API044Result>("API-044", { method: "POST", scope, body: { topic: String(fields.get("topic")).trim() } });
        setSelected(row.id);
      })}>
        <label>Article topic<input name="topic" maxLength={120} required disabled={busy}/></label>
        <button disabled={busy}>Create article</button>
      </form>
      {!!articles.items.length && <form onSubmit={(event) => submit(event, async (fields) => {
        const body: API045Request = { language: fields.get("language") === "ta" ? "ta" : "en", content: String(fields.get("content")).trim() };
        await requestIdentity("API-045", { id: selected, method: "POST", scope, body });
      })}>
        <label>Article<select value={selected} onChange={(event) => setSelected(event.target.value)} required disabled={busy}>
          <option value="">Select an article</option>
          {articles.items.map((row) => <option value={row.id} key={row.id}>{row.topic}</option>)}
        </select></label>
        <label>Draft language<select name="language" disabled={busy}><option value="en">English</option><option value="ta">Tamil</option></select></label>
        <label>Draft content<textarea name="content" maxLength={4000} required disabled={busy}/></label>
        <button disabled={busy || !selected}>Save draft</button>
      </form>}
      {articles.next_cursor && <button type="button" disabled={busy} onClick={() => void run(async () => {
        const next = await requestIdentity<API093Result>("API-093", { scope, cursor: articles.next_cursor ?? undefined });
        setArticles({ items: [...articles.items, ...next.items], next_cursor: next.next_cursor });
      })}>Load more articles</button>}
    </>}
    {versions && <section aria-label="Review history">
      <h4>Review history</h4>
      {!versions.items.length && <p>No versions recorded.</p>}
      {versions.items.map((row) => <article key={row.id}>
        <h5>{row.topic} · {row.language} · Revision {row.revision}</h5>
        <p>{row.state}</p><p className="guidance-content">{row.content}</p>
        {row.approved_at && <p>Approved <time dateTime={row.approved_at}>{new Date(row.approved_at).toLocaleString()}</time> by {row.approved_by}</p>}
        {row.version != null && row.state && Object.hasOwn(actions, row.state) && actions[row.state as keyof typeof actions].map((state) =>
          <button type="button" key={state} disabled={busy} onClick={() => void run(async () => {
            const body: API046Request = { state };
            await requestIdentity("API-046", { method: "PATCH", id: row.id, scope, version: row.version ?? undefined, body });
            refresh();
          })}>{verbs[state]}</button>)}
      </article>)}
      {versions.next_cursor && <button type="button" disabled={busy} onClick={() => void run(async () => {
        const next = await requestIdentity<API043Result>("API-043", { scope, cursor: versions.next_cursor ?? undefined });
        setVersions({ items: [...versions.items, ...next.items], next_cursor: next.next_cursor });
      })}>Load older versions</button>}
    </section>}
  </section>;
}
