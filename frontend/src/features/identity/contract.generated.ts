// Generated from contracts/openapi.yaml
export const identityPaths = {"API-003":"/api/v1/auth/csrf/","API-004":"/api/v1/auth/session/","API-005":"/api/v1/auth/session/","API-006":"/api/v1/auth/session/","API-007":"/api/v1/organizations/","API-008":"/api/v1/organizations/","API-009":"/api/v1/memberships/","API-010":"/api/v1/memberships/","API-011":"/api/v1/memberships/{id}/","API-012":"/api/v1/accounts/{id}/"} as const;
export type API003Result = { csrf_token: string; };
export type API004Request = { login: string; password: string; };
export type API004Result = { user_id: string; organization_id?: string; can_create_organization: boolean; };
export type API005Result = { user_id: string; organization_id?: string; can_create_organization: boolean; };
export type API006Result = { user_id?: string; organization_id?: string; };
export type API007Result = { items: Array<{ id: string; created_at?: string; code?: string | null; state?: string | null; version?: number | null; }>; next_cursor: string | null; };
export type API008Request = { code: string; display_name: string; };
export type API008Result = { id: string; created_at?: string; code?: string | null; state?: string | null; version?: number | null; };
export type API009Result = { items: Array<{ id: string; created_at?: string; role?: string | null; state?: string | null; version?: number | null; user_id: string; account_version?: number; account_active?: boolean; }>; next_cursor: string | null; };
export type API010Request = { user_id: string; role: string; };
export type API010Result = { id: string; created_at?: string; role?: string | null; state?: string | null; version?: number | null; user_id: string; account_version?: number; account_active?: boolean; };
export type API011Request = { role?: string; state?: "pending" | "active" | "suspended" | "revoked"; };
export type API011Result = { id: string; created_at?: string; role?: string | null; state?: string | null; version?: number | null; user_id: string; account_version?: number; account_active?: boolean; };
export type API012Request = { is_active: boolean; };
export type API012Result = { id: string; created_at?: string; is_active?: boolean; version?: number | null; };
