import { discard, resume, type Entry } from "./storage";

export const offlineCopy = {
  en: {
    heading: "Offline reports", draft: "Draft saved on this device", queue: "Queue report",
    queued: "Queued on this device. Server receipt pending.", synchronizing: "Synchronizing",
    received: "Server received. Dispatch unconfirmed.", failed: "Synchronization failed", expired: "Expired",
    offline: "Offline. Reports stay on this device until synchronization succeeds.",
    storage: "Offline storage is unavailable.", retry: "Retry synchronization", discard: "Remove from this device", open: "Open receipt",
    session: "Sign in again with the same account and organization, then retry.",
    proof: "The anonymous receipt proof was lost. This report cannot be retried.",
    rejected: "The server rejected this submission.",
  },
  ta: {
    heading: "இணைப்பில்லா அறிக்கைகள்", draft: "வரைவு இந்தச் சாதனத்தில் சேமிக்கப்பட்டது", queue: "அறிக்கையை வரிசையில் சேர்",
    queued: "இந்தச் சாதனத்தின் வரிசையில் உள்ளது. சேவையக ரசீது நிலுவையில் உள்ளது.", synchronizing: "ஒத்திசைக்கிறது",
    received: "சேவையகம் பெற்றது. உதவி அனுப்பியது உறுதியாகவில்லை.", failed: "ஒத்திசைவு தோல்வியடைந்தது", expired: "காலாவதியானது",
    offline: "இணைப்பு இல்லை. ஒத்திசைவு நிறைவடையும் வரை அறிக்கைகள் இந்தச் சாதனத்திலேயே இருக்கும்.",
    storage: "இணைப்பில்லா சேமிப்பகத்தைப் பயன்படுத்த முடியவில்லை.", retry: "மீண்டும் ஒத்திசை", discard: "இந்தச் சாதனத்திலிருந்து நீக்கு", open: "ரசீதைத் திற",
    session: "அதே கணக்கிலும் அமைப்பிலும் மீண்டும் உள்நுழைந்து முயலவும்.",
    proof: "அடையாளமற்ற ரசீதுச் சான்று தொலைந்தது. இந்த அறிக்கையை மீண்டும் அனுப்ப முடியாது.",
    rejected: "சேவையகம் இந்த அறிக்கையை நிராகரித்தது.",
  },
};

export function QueueStatus({ entries, language, connected, update, onError, openReceipt, canOpen, onDiscard }: {
  entries: Entry[]; language: keyof typeof offlineCopy; connected: boolean;
  update: () => void; onError: () => void;
  openReceipt: (id: string) => Promise<void>; canOpen: (id: string) => boolean;
  onDiscard: (id: string) => void;
}) {
  const text = offlineCopy[language];
  return <section className="offline-status" aria-labelledby="offline-heading">
    <h3 id="offline-heading">{text.heading}</h3>
    {!connected && <p role="status">{text.offline}</p>}
    {!!entries.length && <ul aria-live="polite">
      {entries.map(({ id, scope, state, reason }) => <li key={id}>
        <p>{text[state]} <small>{id.slice(0, 8)}</small></p>
        {reason && reason !== "retry" && <p>{text[reason]}</p>}
        {state === "received" && connected && canOpen(id) &&
          <button type="button" onClick={() => void openReceipt(id).catch(onError)}>{text.open}</button>}
        {state === "failed" && (reason === "retry" || reason === "session") &&
          <button type="button" onClick={() => void resume(id, scope).then(update, onError)}>{text.retry}</button>}
        {state !== "synchronizing" &&
          <button type="button" onClick={() => void discard(id, scope).then(() => { onDiscard(id); update(); }, onError)}>{text.discard}</button>}
      </li>)}
    </ul>}
  </section>;
}
