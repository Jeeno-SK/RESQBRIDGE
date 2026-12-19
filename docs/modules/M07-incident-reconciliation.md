# M07 — Incident Intelligence and Reconciliation

**Approved MVP scope**

## 1. Module identifier and name

M07 — Incident Intelligence and Reconciliation

## 2. Purpose and objectives

Anchor the UIR to one incident identity and preserve reversible associations.

## 3. Problem addressed

Several reports may describe one event or appear similar by mistake.

## 4. Functional responsibilities

**Service boundary.** UIR identity only. Constituent records stay with owners.

- Establish the Unified Incident Record.
- Generate possible duplicate-report candidates.
- Support authorized human-reviewed report linking.
- Preserve report provenance.
- Support reversible linking and unlinking.
- Manage incident lifecycle.
- Maintain incident event history.
- Provide incident information to downstream modules.

## 5. Explicit exclusions

Do not own resource assignments, hospital records or victim observations.

## 6. Actors and authorized users

Active dispatchers review incident evidence and write reconciliations within their organization.

## 7. Functional requirements with unique identifiers

- **FR-M07-001** — Establish the Unified Incident Record. A single incident identity anchors the UIR.
- **FR-M07-002** — Generate possible duplicate-report candidates. A candidate appears without an automatic merge.
- **FR-M07-003** — Support authorized human-reviewed report linking. Both links resolve to the same incident.
- **FR-M07-004** — Preserve report provenance. Both originals and their source references remain intact.
- **FR-M07-005** — Support reversible linking and unlinking. Only that active link disappears and its history remains.
- **FR-M07-006** — Manage incident lifecycle. Incident state remains unchanged.
- **FR-M07-007** — Maintain incident event history. Both actions remain distinguishable in history.
- **FR-M07-008** — Provide incident information to downstream modules. The view contains authorized references without changing constituent records.

## 8. Mandatory implementation prerequisites

M03, M04.

## 9. Optional runtime integrations

M08, M09 and M12 may read incident context later.

## 10. Backend components and proposed files

Under `backend/apps/incident_reconciliation/` use `__init__.py`, `apps.py`, `services.py` (find_candidates), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/incident-reconciliation/` propose `components/LinkReview.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Provide `pages/` for the full workflow.

## 12. Database entity ownership

incidents, incident_reports, match_candidates, incident_events. The incident aggregate is the proposed authoritative UIR identity. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — incidents, incident_reports, match_candidates, incident_events. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Create and inspect incident, list candidates, review links, unlink, transition incident. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `find_candidates`, `link_report`, `unlink_report`, `select_incident`.

Event boundary — ReportLinked, ReportUnlinked, IncidentChanged. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Suggest candidate → human review → link or decline → reverse by reviewed unlink. Record lifecycle history.

Apply both matching windows when observations are complete. With one missing
dimension, require agreement in a recorded location note or hazard observation
and require the available dimension to meet its window. If both dimensions
are absent, use explicit manual review and linking. Compare recorded location
notes, hazard wording and victim estimates without rewriting them. M03 has no
separate incident-type field. Type is left unknown, and road information is
available only through the recorded location note. The chosen M04 resolution
can anchor matching while its original M03 report remains traceable.

Generate and retain suggestions when opening an incident, entering review or
linking a report. For arrivals after those actions, an operator can invoke
`refresh_incident_candidates ACTOR_ID ORGANIZATION_ID INCIDENT_ID` with an
active dispatcher scoped to the incident. Reading API-030 does not generate
rows. Acceptance follows explicit report linking. Closure is blocked until
the authorized M13 assignment check is available.

## 16. Input validation and error handling

Reject invalid references, stale associations and unauthorized lifecycle changes. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Multiple reports can be linked to one incident.
- Original reports remain preserved.
- Incorrect associations can be reversed.
- Matching suggestions do not automatically merge incidents.
- Unauthorized incident changes are rejected.

## 18. Failure handling and recovery behavior

Roll back failed association and history changes together. Retain candidate evidence for review.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md) and
record observed results in the [M07 acceptance evidence](../deployment/M07_ACCEPTANCE.md).

- **TC-M07-001** (FR-M07-001) — Create an incident from a reviewed report. **AC-M07-001** — A single incident identity anchors the UIR.
- **TC-M07-002** (FR-M07-002) — Generate a likely match between two reports. **AC-M07-002** — A candidate appears without an automatic merge.
- **TC-M07-003** (FR-M07-003) — Approve two report links to one incident. **AC-M07-003** — Both links resolve to the same incident.
- **TC-M07-004** (FR-M07-004) — Compare originals before and after reconciliation. **AC-M07-004** — Both originals and their source references remain intact.
- **TC-M07-005** (FR-M07-005) — Reverse one incorrect association. **AC-M07-005** — Only that active link disappears and its history remains.
- **TC-M07-006** (FR-M07-006) — Try an unauthorized incident transition. **AC-M07-006** — Incident state remains unchanged.
- **TC-M07-007** (FR-M07-007) — Inspect the timeline after link and unlink. **AC-M07-007** — Both actions remain distinguishable in history.
- **TC-M07-008** (FR-M07-008) — Read an incident from a downstream selector. **AC-M07-008** — The view contains authorized references without changing constituent records.

## 20. Completion checklist and unresolved decisions

- [x] Approve the service boundary and the [reconciliation amendment](../security/DECISIONS.md#approved-m07-reconciliation-amendment).
- [x] Verify prerequisites, owner access and the reconciliation workflow against approved contracts.
- [x] Run mapped local cases and regression checks. See the [acceptance evidence](../deployment/M07_ACCEPTANCE.md).

Baseline [REST operations](../api/OPERATIONS.md) API-027, API-028, API-029, API-030, API-031, API-032, API-033, API-034 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
