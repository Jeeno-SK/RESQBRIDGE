import { identityPaths } from "./contract.generated";

export class IdentityError extends Error {
  constructor(readonly status: number) {
    super("Identity request failed");
  }
}

type Options = {
  method?: "GET" | "POST" | "PATCH" | "DELETE";
  body?: object;
  id?: string;
  scope?: string;
  version?: number;
  cursor?: string;
  query?: URLSearchParams;
  onHeaders?: (headers: Headers) => void;
  signal?: AbortSignal;
  receiptProof?: string;
  replacementProof?: string;
  replayPrincipal?: string;
};

export async function requestIdentity<Result>(operation: keyof typeof identityPaths, options: Options = {}): Promise<Result> {
  const { method = "GET", body, id, scope, version, cursor, signal, receiptProof, replacementProof, replayPrincipal } = options;
  const path = identityPaths[operation].replace("{id}", encodeURIComponent(id ?? ""));
  if ((receiptProof || replacementProof || replayPrincipal) && window.location.protocol !== "https:") {
    throw new IdentityError(400);
  }
  const headers = new Headers();
  if (receiptProof) headers.set("X-Receipt-Proof", receiptProof);
  if (replacementProof) headers.set("X-New-Receipt-Proof", replacementProof);
  if (replayPrincipal) headers.set("X-Report-Replay-Principal", replayPrincipal);
  if (scope) headers.set("X-Organization-ID", scope);
  if (version !== undefined) headers.set("If-Match", `"${version}"`);
  if (body) headers.set("Content-Type", "application/json");
  if (method !== "GET") {
    const csrf = await requestIdentity<{ csrf_token: string }>("API-003", { signal });
    headers.set("X-CSRFToken", csrf.csrf_token);
  }
  const params = new URLSearchParams(options.query);
  if (cursor) params.set("cursor", cursor);
  const query = params.size ? `?${params.toString()}` : "";
  const response = await fetch(path + query, {
    method, headers, credentials: "same-origin", cache: "no-store", signal,
    body: body && JSON.stringify(body),
  });
  if (!response.ok) throw new IdentityError(response.status);
  options.onHeaders?.(response.headers);
  return (response.status === 204 ? undefined : await response.json()) as Result;
}

export async function readAll<Row>(
  operation: "API-007" | "API-009", options: Options = {},
): Promise<Row[]> {
  const rows: Row[] = [];
  let cursor: string | null = null;
  do {
    const page: { items: Row[]; next_cursor: string | null } = await requestIdentity(operation, {
      ...options, cursor: cursor ?? undefined,
    });
    rows.push(...page.items);
    cursor = page.next_cursor;
  } while (cursor);
  return rows;
}
