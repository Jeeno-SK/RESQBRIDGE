# REST operation inventory

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[OpenAPI](../../contracts/openapi.yaml) supplies shapes and status codes. Table mappings identify the main row or projection source. Cross-owner reads use scoped selectors. M05 operates through M03. Health, CSRF and aggregate views have no dedicated persistence.

| Operation | Owner | HTTP | Primary mapping | Grant |
|---|---|---|---|---|
| API-001 | M00 | GET `/api/v1/health/live/` | Derived | public |
| API-002 | M00 | GET `/api/v1/health/ready/` | Derived | public |
| API-003 | M01 | GET `/api/v1/auth/csrf/` | users | public |
| API-004 | M01 | POST `/api/v1/auth/session/` | users | public |
| API-005 | M01 | GET `/api/v1/auth/session/` | users | session |
| API-006 | M01 | DELETE `/api/v1/auth/session/` | users | session |
| API-007 | M01 | GET `/api/v1/organizations/` | organizations | admin |
| API-008 | M01 | POST `/api/v1/organizations/` | organizations | platform administrator |
| API-009 | M01 | GET `/api/v1/memberships/` | memberships | admin |
| API-010 | M01 | POST `/api/v1/memberships/` | memberships | admin |
| API-011 | M01 | PATCH `/api/v1/memberships/{id}/` | memberships | admin |
| API-012 | M01 | PATCH `/api/v1/accounts/{id}/` | users | admin |
| API-013 | M02 | GET `/api/v1/audit-events/` | audit_events | auditor |
| API-014 | M02 | GET `/api/v1/security-events/` | security_events | auditor |
| API-015 | M03 | POST `/api/v1/reports/` | reports | intake |
| API-016 | M03 | POST `/api/v1/reports/{id}/receipt/access/` | report_receipts | receipt |
| API-017 | M03 | POST `/api/v1/reports/{id}/receipt/rotate/` | report_receipts | receipt |
| API-018 | M03 | POST `/api/v1/reports/{id}/addenda/` | report_addenda | receipt |
| API-019 | M03 | POST `/api/v1/reports/{id}/attachments/` | attachments | reporter |
| API-020 | M04 | POST `/api/v1/location-observations/` | location_observations | dispatcher |
| API-021 | M04 | GET `/api/v1/location-observations/{id}/` | location_observations | dispatcher |
| API-022 | M04 | POST `/api/v1/location-observations/{id}/resolutions/` | location_resolutions | dispatcher |
| API-023 | M06 | POST `/api/v1/ai-jobs/` | ai_jobs | reporter |
| API-024 | M06 | GET `/api/v1/ai-jobs/{id}/` | ai_jobs | reporter |
| API-025 | M06 | GET `/api/v1/ai-jobs/{id}/suggestions/` | ai_jobs | dispatcher |
| API-026 | M06 | PATCH `/api/v1/ai-suggestions/{id}/` | ai_suggestions | dispatcher |
| API-027 | M07 | POST `/api/v1/incidents/` | incidents | dispatcher |
| API-028 | M07 | GET `/api/v1/incidents/` | incidents | dispatcher |
| API-029 | M07 | GET `/api/v1/incidents/{id}/` | incidents | dispatcher |
| API-030 | M07 | GET `/api/v1/incidents/{id}/match-candidates/` | incidents | dispatcher |
| API-031 | M07 | PATCH `/api/v1/match-candidates/{id}/` | match_candidates | dispatcher |
| API-032 | M07 | POST `/api/v1/incidents/{id}/report-links/` | incident_reports | dispatcher |
| API-033 | M07 | POST `/api/v1/incident-reports/{id}/unlink/` | incident_reports | dispatcher |
| API-034 | M07 | PATCH `/api/v1/incidents/{id}/` | incidents | dispatcher |
| API-035 | M08 | POST `/api/v1/hazard-observations/` | hazard_observations | dispatcher |
| API-036 | M08 | GET `/api/v1/hazard-observations/` | hazard_observations | dispatcher |
| API-037 | M08 | PATCH `/api/v1/hazard-observations/{id}/` | hazard_observations | dispatcher |
| API-038 | M09 | POST `/api/v1/victims/` | victims | responder |
| API-039 | M09 | GET `/api/v1/victims/{id}/` | victims | responder |
| API-040 | M09 | POST `/api/v1/victims/{id}/observations/` | victim_observations | responder |
| API-041 | M09 | GET `/api/v1/victims/{id}/observations/` | victim_observations | responder |
| API-092 | M09 | GET `/api/v1/victims/?incident_id={id}` | victims | scoped dispatcher or assigned responder |
| API-042 | M10 | GET `/api/v1/guidance/` | guidance_versions | public |
| API-043 | M10 | GET `/api/v1/guidance-versions/` | guidance_versions | admin |
| API-044 | M10 | POST `/api/v1/guidance-articles/` | guidance_articles | admin |
| API-045 | M10 | POST `/api/v1/guidance-articles/{id}/versions/` | guidance_versions | admin |
| API-046 | M10 | PATCH `/api/v1/guidance-versions/{id}/` | guidance_versions | admin |
| API-093 | M10 | GET `/api/v1/guidance-articles/` | guidance_articles | admin |
| API-047 | M11 | POST `/api/v1/volunteer-profiles/` | volunteer_profiles | volunteer |
| API-048 | M11 | POST `/api/v1/volunteer-profiles/{id}/qualifications/` | volunteer_profiles | admin |
| API-049 | M11 | PATCH `/api/v1/volunteer-profiles/{id}/verification/` | volunteer_profiles | admin |
| API-050 | M11 | PATCH `/api/v1/volunteer-profiles/{id}/availability/` | volunteer_profiles | volunteer |
| API-051 | M11 | POST `/api/v1/volunteer-tasks/` | volunteer_tasks | dispatcher |
| API-052 | M11 | POST `/api/v1/volunteer-tasks/{id}/acknowledge/` | volunteer_tasks | volunteer |
| API-053 | M11 | POST `/api/v1/volunteer-tasks/{id}/cancel/` | volunteer_tasks | dispatcher |
| API-054 | M12 | GET `/api/v1/dispatch/queue/` | incidents | dispatcher |
| API-055 | M12 | GET `/api/v1/incidents/{id}/timeline/` | incidents | dispatcher |
| API-056 | M12 | GET `/api/v1/incidents/{id}/provenance/` | incidents | dispatcher |
| API-057 | M12 | POST `/api/v1/incidents/{id}/decisions/` | dispatch_decisions | dispatcher |
| API-058 | M13 | POST `/api/v1/resources/` | resources | dispatcher |
| API-059 | M13 | GET `/api/v1/resources/` | resources | dispatcher |
| API-060 | M13 | PATCH `/api/v1/resources/{id}/` | resources | dispatcher |
| API-061 | M13 | GET `/api/v1/resources/{id}/history/` | resources | dispatcher |
| API-062 | M13 | POST `/api/v1/assignments/` | assignments | dispatcher |
| API-063 | M13 | PATCH `/api/v1/assignments/{id}/` | assignments | responder |
| API-064 | M14 | POST `/api/v1/hospitals/` | hospitals | admin |
| API-065 | M14 | POST `/api/v1/hospitals/{id}/capabilities/` | hospital_capabilities | hospital |
| API-066 | M14 | POST `/api/v1/hospitals/{id}/readiness/` | readiness_snapshots | hospital |
| API-067 | M14 | GET `/api/v1/hospitals/{id}/readiness/` | readiness_snapshots | hospital |
| API-068 | M14 | GET `/api/v1/hospitals/{id}/readiness/history/` | readiness_snapshots | hospital |
| API-069 | M15 | POST `/api/v1/handovers/` | handovers | responder |
| API-070 | M15 | GET `/api/v1/handovers/{id}/` | handovers | hospital |
| API-071 | M15 | POST `/api/v1/handovers/{id}/versions/` | handover_versions | responder |
| API-072 | M15 | POST `/api/v1/handover-versions/{id}/send/` | handover_versions | responder |
| API-073 | M15 | POST `/api/v1/handover-versions/{id}/acknowledge/` | handover_versions | hospital |
| API-074 | M15 | POST `/api/v1/handovers/{id}/cancel/` | handovers | responder |
| API-075 | M16 | POST `/api/v1/messages/` | messages | dispatcher |
| API-076 | M16 | GET `/api/v1/messages/{id}/attempts/` | delivery_attempts | session |
| API-077 | M16 | POST `/api/v1/messages/{id}/retry/` | messages | dispatcher |
| API-078 | M16 | POST `/api/v1/messages/{id}/acknowledge/` | messages | session |
| API-079 | M17 | GET `/api/v1/integrations/health/` | integration_configs | operator |
| API-080 | M17 | POST `/api/v1/integration-configs/` | integration_configs | operator |
| API-081 | M17 | PATCH `/api/v1/integration-configs/{id}/` | integration_configs | operator |
| API-082 | M17 | POST `/api/v1/integration-configs/{id}/mock-attempts/` | integration_attempts | operator |
| API-083 | M17 | GET `/api/v1/integration-attempts/{id}/` | integration_attempts | operator |
| API-084 | M18 | GET `/api/v1/analytics/metrics/` | Derived | auditor |
| API-085 | M19 | POST `/api/v1/scenario-definitions/` | scenario_definitions | operator |
| API-086 | M19 | POST `/api/v1/simulation-runs/` | simulation_runs | operator |
| API-087 | M19 | GET `/api/v1/simulation-runs/{id}/results/` | simulation_results | operator |
| API-088 | M19 | POST `/api/v1/simulation-runs/{id}/reset/` | simulation_runs | operator |

## M14 grant administration

| Operation | Owner | HTTP | Primary mapping | Grant |
|---|---|---|---|---|
| API-089 | M14 | POST `/api/v1/hospitals/{id}/access-grants/` | hospital_access_grants | admin |
| API-090 | M14 | POST `/api/v1/hospitals/{id}/access-grants/{grant_id}/revoke/` | hospital_access_grants | admin |

## M12 implementation contract

API-054 pages incident rows within one dispatcher organization. The `q`
parameter searches case-insensitive incident IDs (hyphens are optional),
`state` filters the lifecycle state and `sort` accepts `newest` or `oldest`.
The response includes organization-wide counts by state. Cursors are bound
to the actor, organization and filters.

API-055 returns ordered incident history and attributed simulated decisions.
API-056 publishes the scoped M07 location and report provenance projections.
API-057 requires the incident ETag in `If-Match`, plus a decision, rationale,
and operation UUID. A retry with the same organization, actor, incident,
operation UUID and content returns the existing result. Changed content or
identity under a reused operation UUID returns 409. A stale new decision
returns 412. Decisions preserve the submitted rationale and leave the UIR
lifecycle to M07.

API-091 is GET `/api/v1/assignments/{id}/`. A scoped dispatcher or the exact
active intended responder can read state, the current ETag, permitted actions
and actor-attributed history. API-062 requires the intended responder
membership reference. See the [approved M13 contract changes](../deployment/M13_ACCEPTANCE.md#approved-contract-changes).
