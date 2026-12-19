import { useEffect, useState } from "react";
import { requestIdentity } from "../identity/api";
import type { API042Result } from "../identity/contract.generated";
import { notice } from "./notice";
import "./guidance.css";

export const guidanceEnabled = ["m10", "stage3"].includes(import.meta.env.VITE_RESQ_RELEASE_PROFILE);

export function GuidanceReader() {
  const [language, setLanguage] = useState<keyof typeof notice>("en");
  const [result, setResult] = useState<API042Result>();
  const [offline, setOffline] = useState(!navigator.onLine);
  const [failed, setFailed] = useState(false);
  const [limit, setLimit] = useState(1);
  const [refresh, setRefresh] = useState(0);
  const messages = notice[language];

  useEffect(() => {
    if (location.protocol === "https:" && "serviceWorker" in navigator) {
      void navigator.serviceWorker.register("/guidance/sw.js", { scope: "/guidance/" }).catch(() => undefined);
    }
  }, []);

  useEffect(() => {
    document.documentElement.lang = language;
    const controller = new AbortController();
    let generation = 0;
    async function read() {
      const current = ++generation;
      const disconnected = !navigator.onLine;
      setOffline(disconnected);
      if (disconnected) { setResult(undefined); return; }
      const first: API042Result = { items: [], next_cursor: null };
      let cursor: string | undefined;
      try {
        for (let index = 0; index < limit; index += 1) {
          const page = await requestIdentity<API042Result>("API-042", {
            query: new URLSearchParams({ language }), cursor, signal: controller.signal,
          });
          first.items.push(...page.items);
          first.next_cursor = page.next_cursor;
          cursor = page.next_cursor ?? undefined;
          if (!cursor) break;
        }
        if (current === generation && !controller.signal.aborted) { setResult(first); setFailed(false); }
      } catch {
        if (current === generation && !controller.signal.aborted) { setResult(undefined); setFailed(true); }
      }
    }
    const update = () => void read();
    const timer = window.setInterval(update, 15000);
    window.addEventListener("online", update);
    window.addEventListener("offline", update);
    window.addEventListener("focus", update);
    update();
    return () => {
      controller.abort();
      clearInterval(timer);
      window.removeEventListener("online", update);
      window.removeEventListener("offline", update);
      window.removeEventListener("focus", update);
    };
  }, [language, limit, refresh]);

  return <main className="guidance-reader">
    <a href="/">RESQBRIDGE</a>
    <h1>{messages.title}</h1>
    <aside aria-label={language === "en" ? "Prototype limitations" : "முன்மாதிரியின் வரம்புகள்"}>
      <p>{messages.limitation}</p><p>{messages.emergency}</p>
    </aside>
    <button onClick={() => { setResult(undefined); setLimit(1); setLanguage(language === "en" ? "ta" : "en"); }}>
      {language === "en" ? "தமிழ்" : "English"}
    </button>
    <button onClick={() => { setResult(undefined); setRefresh((old) => old + 1); }}>
      {language === "en" ? "Refresh guidance" : "வழிகாட்டலைப் புதுப்பி"}
    </button>
    {offline || failed ? <p role="status">{offline ? messages.offline : language === "en" ? "Published guidance is currently unavailable." : "வெளியிடப்பட்ட வழிகாட்டல் தற்போது கிடைக்கவில்லை."}</p>
      : result && (!result.items.length ? <p>{language === "en" ? "No published English guidance is available." : "வெளியிடப்பட்ட தமிழ் வழிகாட்டல் கிடைக்கவில்லை."}</p>
        : result.items.map((item) => <article key={item.id}>
          <h2>{item.topic}</h2><p>{language === "en" ? "Revision" : "பதிப்பு"} {item.revision}</p>
          <p className="guidance-content">{item.content}</p>
        </article>))}
    {!offline && result?.next_cursor && <button onClick={() => setLimit((old) => old + 1)}>{language === "en" ? "Load more" : "மேலும் ஏற்று"}</button>}
  </main>;
}
