import { useEffect, useState } from "react";
import { ReportForm } from "./features/witness-reporting/ReportForm";
import { GuidanceReader, guidanceEnabled } from "./features/guidance/GuidanceReader";
import { Session } from "./features/identity/Session";
import { createRoot } from "react-dom/client";
import { readReadiness, type HealthStatus } from "./lib/api";
import { offlineEnabled } from "./features/offline-sync/useOfflineReport";

const messages = {
  en: { simulation: "Simulation only", lang: "தமிழ்", check: "Check readiness", ready: "Ready", unavailable: "Unavailable", checking: "Checking" },
  ta: { simulation: "உருவகப்படுத்தல் மட்டும்", lang: "English", check: "தயார்நிலையைச் சரிபார்", ready: "தயார்", unavailable: "கிடைக்கவில்லை", checking: "சரிபார்க்கிறது" },
};

function App() {
  const [language, setLanguage] = useState<keyof typeof messages>("en");
  const [status, setStatus] = useState<HealthStatus | "checking">("checking");
  const [attempt, setAttempt] = useState(0);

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
  return (
    <main>
      <h1>RESQBRIDGE</h1>
      <p>{text.simulation}</p>
      <button onClick={() => setLanguage(language === "en" ? "ta" : "en")}>{text.lang}</button>
      <p role="status">{status === "ok" ? text.ready : text[status]}</p>
      <button onClick={() => { setStatus("checking"); setAttempt(attempt + 1); }}>{text.check}</button>
      {guidanceEnabled && <p><a href="/guidance/">{language === "en" ? "First-response guidance" : "முதற்கட்ட உதவி வழிகாட்டல்"}</a></p>}
      <ReportForm language={language} />
      <Session language={language} />
    </main>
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
