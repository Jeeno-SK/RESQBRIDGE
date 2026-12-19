import { useEffect, useRef, useState, type FormEvent } from "react";
import { offlineSessionChanged } from "../offline-sync/useOfflineReport";
import { guidanceEnabled } from "../guidance/GuidanceReader";
import { GuidanceAdmin } from "../guidance/GuidanceAdmin";

import { AuditHistory } from "../security-audit/AuditHistory";
import { ResourceCoordination } from "../resource-coordination/ResourceCoordination";
import { Communications } from "../communications/Communications";
import { DispatchCenter } from "../dispatch-center/DispatchCenter";
import { IncidentReview } from "../incident-reconciliation/IncidentReview";
import { clearLocationReview, LocationReview } from "../location-resolution/LocationReview";
import { IdentityError, readAll, requestIdentity } from "./api";
import type { API005Result, API007Result, API009Result } from "./contract.generated";

const messages = {
  en: {
    heading: "Account access", login: "Login", password: "Password", signIn: "Sign in",
    signOut: "Sign out", expired: "Sign in again to continue.", failed: "The request failed.",
    stale: "The record changed. Reload and review it before trying again.", reload: "Reload",
    org: "Organization", code: "Organization code", name: "Display name", create: "Create organization",
    members: "Memberships", account: "Account ID", role: "Role", add: "Add membership", save: "Save",
    activate: "Activate account", deactivate: "Deactivate account", state: "Membership state",
    help: "Sign in with your authorized synthetic account.", accountTab: "Account",
    auditTab: "Audit", dispatchTab: "Dispatch", accessTab: "Message & assignment access",
    locationTab: "Location review", incidentTab: "Incident review", operationsTab: "Dispatcher access",
    navigation: "Workspace navigation", workspace: "Workspace", orgSetup: "Organization setup", loading: "Checking account access…",
    noManagement: "This account has no organization administration controls.",
  },
  ta: {
    heading: "கணக்கு அணுகல்", login: "உள்நுழைவுப் பெயர்", password: "கடவுச்சொல்", signIn: "உள்நுழை",
    signOut: "வெளியேறு", expired: "தொடர மீண்டும் உள்நுழையவும்.", failed: "கோரிக்கை தோல்வியடைந்தது.",
    stale: "பதிவு மாறிவிட்டது. மீண்டும் ஏற்றி சரிபார்க்கவும்.", reload: "மீண்டும் ஏற்று",
    org: "நிறுவனம்", code: "நிறுவனக் குறியீடு", name: "காட்சிப் பெயர்", create: "நிறுவனத்தை உருவாக்கு",
    members: "உறுப்பினர்கள்", account: "கணக்கு அடையாளம்", role: "பங்கு", add: "உறுப்பினர் சேர்", save: "சேமி",
    activate: "கணக்கைச் செயல்படுத்து", deactivate: "கணக்கை முடக்கு", state: "உறுப்பினர் நிலை",
    help: "அங்கீகரிக்கப்பட்ட செயற்கைக் கணக்கைப் பயன்படுத்தி உள்நுழையவும்.", accountTab: "கணக்கு",
    auditTab: "தணிக்கை", dispatchTab: "அனுப்பீடு", accessTab: "செய்தி மற்றும் பணி அணுகல்",
    locationTab: "இட மதிப்பாய்வு", incidentTab: "சம்பவ மதிப்பாய்வு", operationsTab: "ஒருங்கிணைப்பாளர் அணுகல்",
    navigation: "பணியிட வழிசெலுத்தல்", workspace: "பணியிடம்", orgSetup: "நிறுவன அமைப்பு", loading: "கணக்கு அணுகல் சரிபார்க்கப்படுகிறது…",
    noManagement: "இந்தக் கணக்கில் நிறுவன நிர்வாகக் கட்டுப்பாடுகள் இல்லை.",
  },
};

const roles = ["reporter", "dispatcher", "responder", "hospital", "volunteer", "admin", "auditor", "operator"];
const states = ["pending", "active", "suspended", "revoked"];
type Organization = API007Result["items"][number];
type Membership = API009Result["items"][number];
type Panel = "account" | "audit" | "dispatch" | "location" | "incidents" | "access";

export function Session({ language, onSessionChange }: {
  language: keyof typeof messages;
  onSessionChange: (active: boolean) => void;
}) {
  const text = messages[language];
  const [session, setSession] = useState<API005Result>();
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [memberships, setMemberships] = useState<Membership[]>([]);
  const [scope, setScope] = useState("");
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState<"expired" | "failed" | "stale">();
  const scopeRef = useRef("");
  const [panel, setPanel] = useState<Panel>();
  const [dispatchAllowed, setDispatchAllowed] = useState(false);
  const [locationTarget, setLocationTarget] = useState<{ report: string; scope: string }>();
  const [incidentTarget, setIncidentTarget] = useState<{ resolution: string; scope: string }>();
  const signedIn = Boolean(session);

  useEffect(() => onSessionChange(signedIn), [signedIn, onSessionChange]);

  function clear() {
    if (session) clearLocationReview(session.user_id);
    setSession(undefined);
    setOrganizations([]);
    setMemberships([]);
    setScope("");
    setPanel(undefined);
    setDispatchAllowed(false);
    setLocationTarget(undefined);
    setIncidentTarget(undefined);
    scopeRef.current = "";
  }

  async function refresh(preferred: string, signal?: AbortSignal) {
    const orgs = await readAll<Organization>("API-007", { signal }).catch((reason: unknown) => {
      if (reason instanceof IdentityError && reason.status === 403) return [];
      throw reason;
    });
    const next = orgs.some((org) => org.id === preferred) ? preferred : orgs[0]?.id ?? "";
    const members = next ? await readAll<Membership>("API-009", { scope: next, signal }) : [];
    if (!signal?.aborted) {
      setOrganizations(orgs);
      setMemberships(members);
      scopeRef.current = next;
      setScope(next);
    }
  }

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    void requestIdentity<API005Result>("API-005", { signal }).then(async (value) => {
      await refresh(value.organization_id ?? "", signal);
      if (!signal.aborted) setSession(value);
    }).catch((reason: unknown) => {
      if (!signal.aborted && !(reason instanceof IdentityError && reason.status === 401)) {
        setError("failed");
      }
    }).finally(() => { if (!signal.aborted) setBusy(false); });
    return () => controller.abort();
  }, []);

  async function run(action: () => Promise<void>) {
    setBusy(true);
    setError(undefined);
    try {
      await action();
    } catch (reason) {
      if (reason instanceof IdentityError && reason.status === 401) {
        clear();
        setError("expired");
      } else {
        if (reason instanceof IdentityError && reason.status === 403) setMemberships([]);
        setError(reason instanceof IdentityError && reason.status === 412 ? "stale" : "failed");
      }
    } finally {
      setBusy(false);
    }
  }

  function submit(event: FormEvent<HTMLFormElement>, action: (fields: FormData) => Promise<void>) {
    event.preventDefault();
    const fields = new FormData(event.currentTarget);
    void run(() => action(fields));
  }

  const query = new URLSearchParams(location.search);
  const hasAudit = Boolean(session?.audit_organizations?.length);
  const canManage = Boolean(scope || session?.can_create_organization);
  const requested = panel ?? (query.has("assignment") || query.has("message") ? "access"
    : query.has("dispatch") ? "dispatch" : canManage ? "account"
      : hasAudit ? "audit" : dispatchAllowed ? "dispatch" : "access");
  const active = !dispatchAllowed && (requested === "location" || requested === "incidents") ? "dispatch" : requested;
  const panels: { id: Panel; label: string }[] = [
    ...(dispatchAllowed ? [
      { id: "dispatch", label: text.dispatchTab }, { id: "location", label: text.locationTab },
      { id: "incidents", label: text.incidentTab },
    ] as const : [{ id: "dispatch", label: text.operationsTab }] as const),
    { id: "access", label: text.accessTab },
    ...(hasAudit ? [{ id: "audit", label: text.auditTab }] as const : []),
    { id: "account", label: text.accountTab },
  ];

  return (
    <section className={session ? "session workspace" : "session card"} aria-labelledby="identity-heading">
      <header className="section-heading">
        <div><h2 id="identity-heading" tabIndex={-1}>{session ? text.workspace : text.heading}</h2>{!session && <p>{text.help}</p>}</div>
        {session && <button type="button" className="button-secondary" disabled={busy} onClick={() => void run(async () => {
          await requestIdentity("API-006", { method: "DELETE" });
          offlineSessionChanged(session.user_id);
          clear();
        })}>{text.signOut}</button>}
      </header>
      {error && <p role="alert">{text[error]}</p>}
      <fieldset disabled={busy} aria-busy={busy}>
        {!session ? (
          <form className="login-form" onSubmit={(event) => submit(event, async (fields) => {
            const value = await requestIdentity<API005Result>("API-004", {
              method: "POST", body: { login: fields.get("login"), password: fields.get("password") },
            });
            await refresh(value.organization_id ?? "");
            setSession(value);
            offlineSessionChanged();
          })}>
            <label>{text.login} <input name="login" autoComplete="username" required maxLength={120} /></label>
            <label>{text.password} <input name="password" type="password" autoComplete="current-password" required maxLength={120} /></label>
            <button>{text.signIn}</button>
            {busy && <p className="muted" aria-live="polite">{text.loading}</p>}
          </form>
        ) : (
          <>
            <nav className="workspace-nav" aria-label={text.navigation}>
              {panels.map(({ id, label }) => <button key={id} type="button" aria-pressed={active === id}
                aria-controls={`workspace-${id}`} onClick={() => setPanel(id)}>{label}</button>)}
            </nav>
            <div id="workspace-audit" hidden={active !== "audit"} className="card">
              {!!session.audit_organizations?.length && <AuditHistory key={session.user_id + session.audit_organizations.join(",")}
                organizations={session.audit_organizations} language={language}
                onExpired={() => { clear(); setError("expired"); }} />}
            </div>
            <div id="workspace-access" hidden={active !== "access"} className="access-grid">
              {guidanceEnabled && scope && <GuidanceAdmin key={scope} scope={scope} />}
              <Communications key={`communications:${session.user_id}`} />
              <ResourceCoordination key={`assignments:${session.user_id}`} userId={session.user_id} language={language} />
            </div>
            <div id="workspace-location" hidden={active !== "location"} className="card">
              {dispatchAllowed && <LocationReview key={session.user_id} userId={session.user_id} language={language}
                target={locationTarget} organization={session.organization_id}
                onIncident={(target) => { setIncidentTarget(target); setPanel("incidents"); }} />}
            </div>
            <div id="workspace-dispatch" hidden={active !== "dispatch"}>
              <DispatchCenter key={`dispatch:${session.user_id}`} organization={session.organization_id ?? ""} language={language}
                membershipScope={scope} memberships={memberships}
                onAccess={setDispatchAllowed} onLocation={(target) => { setLocationTarget(target); setPanel("location"); }} />
            </div>
            <div id="workspace-incidents" hidden={active !== "incidents"} className="card">
              {dispatchAllowed && <IncidentReview key={incidentTarget?.resolution ?? `incidents:${session.user_id}`} language={language}
                initialScope={incidentTarget?.scope ?? session.organization_id} initialResolution={incidentTarget?.resolution} />}
            </div>
            <div id="workspace-account" hidden={active !== "account"} className="card account-controls">
              <p className="record-meta"><strong>{text.account}</strong><code>{session.user_id}</code></p>
              {!canManage && <p className="empty-state">{text.noManagement}</p>}
              {session.can_create_organization && (
                <><h3>{text.orgSetup}</h3><form className="form-row" onSubmit={(event) => submit(event, async (fields) => {
                  const result = await requestIdentity<Organization>("API-008", {
                    method: "POST", body: { code: fields.get("code"), display_name: fields.get("name") },
                  });
                  await refresh(result.id);
                })}>
                  <label>{text.code} <input name="code" required maxLength={120} /></label>
                  <label>{text.name} <input name="name" required maxLength={120} /></label>
                  <button>{text.create}</button>
                </form></>
              )}
              {scope && (
                <>
                  <div className="form-row"><label>{text.org} <select value={scope} onChange={(event) => {
                    const selected = event.target.value;
                    setMemberships([]);
                    void run(() => refresh(selected));
                  }}>
                    {organizations.map((org) => <option key={org.id} value={org.id}>{org.code ?? org.id}</option>)}
                  </select></label>
                  <button className="button-secondary" onClick={() => void run(() => refresh(scopeRef.current))}>{text.reload}</button></div>
                  <h3>{text.members}</h3>
                  <form className="form-row" onSubmit={(event) => submit(event, async (fields) => {
                    await requestIdentity("API-010", {
                      method: "POST", scope, body: { user_id: fields.get("user"), role: fields.get("role") },
                    });
                    await refresh(scope);
                  })}>
                    <label>{text.account} <select name="user" required>
                      {[...new Set(memberships.filter((member) => member.state !== "revoked").map((member) => member.user_id))].map((id) =>
                        <option key={id} value={id}>{id}</option>)}
                    </select></label>
                    <label>{text.role} <select name="role">{roles.map((role) => <option key={role}>{role}</option>)}</select></label>
                    <button>{text.add}</button>
                  </form>
                  <ul className="member-list">
                    {memberships.map((member) => (
                      <li key={`${member.id}-${member.version}-${member.account_version}`}>
                        <p>{member.user_id} · {member.role} · {member.state}</p>
                        {member.state !== "revoked" && (
                          <form className="form-row" onSubmit={(event) => submit(event, async (fields) => {
                            await requestIdentity("API-011", {
                              method: "PATCH", id: member.id, scope, version: member.version ?? undefined,
                              body: { state: fields.get("state"), role: fields.get("role") },
                            });
                            await refresh(scope);
                          })}>
                            <label>{text.role} <select name="role" defaultValue={member.role ?? undefined}>
                              {roles.map((role) => <option key={role}>{role}</option>)}
                            </select></label>
                            <label>{text.state} <select name="state" defaultValue={member.state ?? undefined}>
                              {states.map((state) => <option key={state}>{state}</option>)}
                            </select></label>
                            <button>{text.save}</button>
                          </form>
                        )}
                        {member.account_version !== undefined && (
                          <button onClick={() => void run(async () => {
                            await requestIdentity("API-012", {
                              method: "PATCH", id: member.user_id, scope, version: member.account_version,
                              body: { is_active: !member.account_active },
                            });
                            if (member.user_id === session.user_id && member.account_active) clear();
                            else await refresh(scope);
                          })}>{member.account_active ? text.deactivate : text.activate}</button>
                        )}
                      </li>
                    ))}
                  </ul>
                </>
              )}
            </div>
          </>
        )}
      </fieldset>
    </section>
  );
}
