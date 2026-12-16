import { healthPaths, healthStatuses } from "./health.generated";

export type HealthStatus = (typeof healthStatuses)[number];

export async function readReadiness(signal?: AbortSignal): Promise<HealthStatus> {
  const response = await fetch(healthPaths.ready, { signal, cache: "no-store" });
  if (response.status === 503) return "unavailable";
  if (!response.ok) throw new Error("Health request failed");
  const body: { status?: unknown } = await response.json();
  const match = healthStatuses.find((value) => value === body.status);
  if (!match) throw new Error("Invalid health response");
  return match;
}
