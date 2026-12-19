# M09 — Multi-Victim Management

**Approved for the `m09` development profile. Owner acceptance tracked separately.**

## 1. Module identifier and name

M09 — Multi-Victim Management

## 2. Purpose and objectives

Keep synthetic victim histories separate within a single incident.

## 3. Problem addressed

Observations can be assigned to the wrong victim during handover.

## 4. Functional responsibilities

**Service boundary.** M15 owns handover versions.

- Maintain separate synthetic victim records within incidents.
- Record non-diagnostic observations.
- Preserve observation history.
- Associate records with authorized simulated workflows.
- Support structured handover preparation.
- Protect victim information from unauthorized access.

## 5. Explicit exclusions

Do not perform automated medical triage, treatment selection or diagnosis.

## 6. Actors and authorized users

Authorized simulated responders and handover preparers. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M09-001** — Maintain separate synthetic victim records within incidents. Two distinct records are returned.
- **FR-M09-002** — Record non-diagnostic observations. Only the second history gains the observation.
- **FR-M09-003** — Preserve observation history. Both observations remain traceable in order.
- **FR-M09-004** — Associate records with authorized simulated workflows. The inconsistent reference is rejected.
- **FR-M09-005** — Support structured handover preparation. The summary contains only that victim’s authorized observations.
- **FR-M09-006** — Protect victim information from unauthorized access. No victim data is returned.

## 8. Mandatory implementation prerequisites

M07.

## 9. Optional runtime integrations

M15 may request a read-only summary later.

## 10. Backend components and proposed files

Under `backend/apps/victim_management/` use `__init__.py`, `apps.py`, `services.py` (register_victim), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/victim-management/` propose `components/VictimHistory.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Embed the component without a dedicated route.

## 12. Database entity ownership

victims, victim_observations. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — victims, victim_observations. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Create victim, list victims by incident, append observation, and read scoped history and summary. API-040 requires the expected incident reference. API-039 and API-041 compose the read-only preparation view. See the [OpenAPI contract](../../contracts/openapi.yaml).

## 14. Internal service interfaces and domain events

Proposed services — `register_victim`, `append_observation`, `select_history`.

Event boundary — VictimRecorded, ObservationAdded. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Select incident → create distinct record → append non-diagnostic observations → expose scoped summary.

## 16. Input validation and error handling

Check incident membership and victim association before every append. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Multiple synthetic victims can be represented independently.
- Observations remain associated with the correct record.
- Unauthorized access is denied.
- Observation history remains traceable.

## 18. Failure handling and recovery behavior

Reject mismatches without moving records. Reload authorized history before resubmission.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. See the [test plan](../TEST_PLAN.md) and the [recorded results](../deployment/M09_ACCEPTANCE.md).

- **TC-M09-001** (FR-M09-001) — Create two synthetic victims in one incident. **AC-M09-001** — Two distinct records are returned.
- **TC-M09-002** (FR-M09-002) — Add an observation to the second record. **AC-M09-002** — Only the second history gains the observation.
- **TC-M09-003** (FR-M09-003) — Append a later observation. **AC-M09-003** — Both observations remain traceable in order.
- **TC-M09-004** (FR-M09-004) — Attempt association with another incident’s record. **AC-M09-004** — The inconsistent reference is rejected.
- **TC-M09-005** (FR-M09-005) — Read a handover summary for one victim. **AC-M09-005** — The summary contains only that victim’s authorized observations.
- **TC-M09-006** (FR-M09-006) — Request a victim outside the caller’s scope. **AC-M09-006** — No victim data is returned.

## 20. Completion checklist and unresolved decisions

- [x] Approve the service boundary, responder assignment predicate, API amendments, and `m09` profile.
- [ ] Verify prerequisites, owner access and VictimHistory workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

The [REST operations](../api/OPERATIONS.md) API-038, API-039, API-040, API-041, and API-092 and the [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
