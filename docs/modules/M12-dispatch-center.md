# M12 — Dispatcher Command Center

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## 1. Module identifier and name

M12 — Dispatcher Command Center

## 2. Purpose and objectives

Provide a scoped human review queue and decision timeline.

## 3. Problem addressed

Combining raw reports and simulated actions can hide their different evidentiary status.

## 4. Functional responsibilities

**Service boundary.** No writes to downstream domains.

- Authorized incident dashboard.
- Incident review queue.
- Search and filtering.
- Review of report provenance.
- Human-reviewed coordination decisions.
- Incident timeline visualization.
- Simulated workflow monitoring.
- Recording decision rationale.

## 5. Explicit exclusions

M12 must not directly mutate entities owned by other modules.

Do not create a mandatory dependency on M13, M14 or M16 before those modules exist.

## 6. Actors and authorized users

Authorized simulated dispatchers. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M12-001** — Authorized incident dashboard. Only the authorized session sees scoped incidents.
- **FR-M12-002** — Incident review queue. Incident review works with no downstream calls.
- **FR-M12-003** — Search and filtering. No matching entry or count leaks.
- **FR-M12-004** — Review of report provenance. Sources remain visible and distinct from verified information.
- **FR-M12-005** — Human-reviewed coordination decisions. The actor is attributable and other domains remain unchanged.
- **FR-M12-006** — Incident timeline visualization. Timeline order matches event history.
- **FR-M12-007** — Simulated workflow monitoring. All three have distinguishable labels.
- **FR-M12-008** — Recording decision rationale. The stored rationale matches the reviewer’s input.

## 8. Mandatory implementation prerequisites

M01, M02, M07.

## 9. Optional runtime integrations

M13, M14 and M16 panels only when present.

## 10. Backend components and proposed files

Under `backend/apps/dispatch_center/` use `__init__.py`, `apps.py`, `services.py` (select_queue), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/dispatch-center/` propose `components/IncidentTimeline.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Provide `pages/` for the full workflow.

## 12. Database entity ownership

dispatch_decisions. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — dispatch_decisions. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Search scoped queue, inspect provenance and timeline, record decision and rationale. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `select_queue`, `select_timeline`, `record_decision`.

Event boundary — DispatchDecisionRecorded. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Select incident → review sources → record actor and rationale → display simulated outcome.

## 16. Input validation and error handling

Check organization scope and rationale. Apply filters before exposing results. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Authorized users can inspect relevant incident records.
- Unauthorized and cross-organization access is denied.
- Decisions are attributable to authorized actors.
- Dashboard states distinguish reports, verified information and simulated actions.

## 18. Failure handling and recovery behavior

Keep review usable without later panels. Refresh stale incidents before recording a decision.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). No case has run.

- **TC-M12-001** (FR-M12-001) — Open the dashboard with and without authorization. **AC-M12-001** — Only the authorized session sees scoped incidents.
- **TC-M12-002** (FR-M12-002) — Load the review queue without M13, M14 or M16. **AC-M12-002** — Incident review works with no downstream calls.
- **TC-M12-003** (FR-M12-003) — Search for a known out-of-organization incident. **AC-M12-003** — No matching entry or count leaks.
- **TC-M12-004** (FR-M12-004) — Inspect linked reports from a candidate incident. **AC-M12-004** — Sources remain visible and distinct from verified information.
- **TC-M12-005** (FR-M12-005) — Record a human decision and compare source records. **AC-M12-005** — The actor is attributable and other domains remain unchanged.
- **TC-M12-006** (FR-M12-006) — Display a fixture with ordered incident events. **AC-M12-006** — Timeline order matches event history.
- **TC-M12-007** (FR-M12-007) — Compare reported, verified and simulated entries. **AC-M12-007** — All three have distinguishable labels.
- **TC-M12-008** (FR-M12-008) — Retrieve a recorded decision. **AC-M12-008** — The stored rationale matches the reviewer’s input.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D01, D02, D04, D06.
- [ ] Verify prerequisites, owner access and IncidentTimeline workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-054, API-055, API-056, API-057 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
