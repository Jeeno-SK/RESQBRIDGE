import type { API041Result } from "../identity/contract.generated";

export function VictimHistory({ rows, language }: {
  rows: API041Result["items"];
  language: "en" | "ta";
}) {
  if (!rows.length) return <p>{language === "ta" ? "கவனிப்புகள் பதிவு செய்யப்படவில்லை." : "No observations recorded."}</p>;
  return <ol className="victim-history">
    {rows.map((row) => <li key={row.id}>
      {row.observed_at && <time dateTime={row.observed_at}>{new Date(row.observed_at).toLocaleString(language)}</time>}
      <p>{row.observation}</p>
    </li>)}
  </ol>;
}
