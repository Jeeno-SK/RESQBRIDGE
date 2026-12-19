import { useCallback, useEffect, useState } from "react";
import { ReportForm } from "./features/witness-reporting/ReportForm";
import { GuidanceReader, guidanceEnabled } from "./features/guidance/GuidanceReader";
import { Session } from "./features/identity/Session";
import { createRoot } from "react-dom/client";
import { readReadiness, type HealthStatus } from "./lib/api";
import { offlineEnabled } from "./features/offline-sync/useOfflineReport";
import "./lib/interface.css";

const workspaceCopy = {
  en: { report: "Witness reporting", workspace: "My workspace", safety: "Use synthetic data only. No real emergency services are contacted.", intro: "Road incident reporting", subtitle: "Submit a synthetic witness report or sign in to coordinate a simulated response.", signIn: "Go to account access" },
  ta: { report: "சாட்சி அறிக்கை", workspace: "எனது பணியிடம்", safety: "செயற்கைத் தரவை மட்டும் பயன்படுத்தவும். உண்மையான அவசர சேவைகள் தொடர்பு கொள்ளப்படாது.", intro: "சாலைச் சம்பவ அறிக்கை", subtitle: "செயற்கைச் சாட்சி அறிக்கையைச் சமர்ப்பிக்கவும் அல்லது உருவக ஒருங்கிணைப்புக்காக உள்நுழையவும்.", signIn: "கணக்கு அணுகலுக்குச் செல்லவும்" },
};

const messages = {
  en: { simulation: "Simulation only", lang: "தமிழ்", check: "Check readiness", ready: "Ready", unavailable: "Unavailable", checking: "Checking" },
  ta: { simulation: "உருவகப்படுத்தல் மட்டும்", lang: "English", check: "தயார்நிலையைச் சரிபார்", ready: "தயார்", unavailable: "கிடைக்கவில்லை", checking: "சரிபார்க்கிறது" },
};

function App() {
  const [language, setLanguage] = useState<keyof typeof messages>("en");
  const [status, setStatus] = useState<HealthStatus | "checking">("checking");
  const [attempt, setAttempt] = useState(0);
  const [signedIn, setSignedIn] = useState(false);
  const [showReport, setShowReport] = useState(false);
  const sessionChanged = useCallback((active: boolean) => {
    setSignedIn(active);
    setShowReport(false);
  }, []);

  useEffect(() => {
    document.documentElement.lang = language;
  }, [language]);

  useEffect(() => {
    const controller = new AbortController();
    void readReadiness(controller.signal).then(
      (result) => { if (!controller.signal.aborted) setStatus(result); },
      () => { if (!controller.signal.aborted) setStatus("unavailable"); },
    );
    return () => controller.abort();
  }, [attempt]);

  const text = messages[language];
  const copy = workspaceCopy[language];
  return (
    <>
      <header className="app-header">
        <div className="app-header-inner">
          <div className="app-brand"><span className="app-mark" aria-hidden="true" />RESQBRIDGE</div>
          <div className="app-tools">
            <button className="language-button" lang={language === "en" ? "ta" : "en"}
              onClick={() => setLanguage(language === "en" ? "ta" : "en")}>{text.lang}</button>
            <div className="health-control">
              <span role="status" className="health-label" data-state={status}>{status === "ok" ? text.ready : text[status]}</span>
              <button className="icon-button" aria-label={text.check} title={text.check} disabled={status === "checking"}
                onClick={() => { setStatus("checking"); setAttempt(attempt + 1); }}><span aria-hidden="true">↻</span></button>
            </div>
          </div>
        </div>
      </header>
      <main className="app-main">
        <div className="simulation-notice"><strong>{text.simulation}</strong><span>{copy.safety}</span></div>
        {signedIn && <nav className="view-nav" aria-label={copy.workspace}>
          <button type="button" aria-pressed={!showReport} onClick={() => setShowReport(false)}>{copy.workspace}</button>
          <button type="button" aria-pressed={showReport} onClick={() => setShowReport(true)}>{copy.report}</button>
        </nav>}
        <div className="page-heading" hidden={signedIn && !showReport}>
          <div><h1>{copy.intro}</h1><p>{copy.subtitle}</p></div>
          {!signedIn && <a className="account-jump" href="#identity-heading">{copy.signIn}</a>}
        </div>
        {guidanceEnabled && <p><a href="/guidance/">{language === "en" ? "First-response guidance" : "முதற்கட்ட உதவி வழிகாட்டல்"}</a></p>}
        <div className={signedIn ? "application-layout" : "application-layout guest-layout"}>
          <div className="report-area" hidden={signedIn && !showReport}><ReportForm language={language} /></div>
          <div className="account-area" hidden={signedIn && showReport}><Session language={language} onSessionChange={sessionChanged} /></div>
        </div>
      </main>
    </>
  );
}

const reader = guidanceEnabled && (location.pathname === "/guidance/" || location.pathname === "/guidance");
createRoot(document.getElementById("root")!).render(reader ? <GuidanceReader /> : <App />);
if (offlineEnabled && "serviceWorker" in navigator) {
  void navigator.serviceWorker.register("/offline-shell.js").catch(() => {
    window.dispatchEvent(new Event("resqbridge-offline-storage-error"));
  });
} else if ("serviceWorker" in navigator) {
  void navigator.serviceWorker.getRegistration().then(async (registration) => {
    if (registration?.active && new URL(registration.active.scriptURL).pathname === "/offline-shell.js") {
      await registration.unregister();
      const names = (await caches.keys()).filter((name) => name.startsWith("resqbridge-public-shell-"));
      await Promise.all(names.map((name) => caches.delete(name)));
    }
  }).catch(() => undefined);
}
