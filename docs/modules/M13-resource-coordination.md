# M13 — Emergency Resource Coordination

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## 1. Module identifier and name

M13 — Emergency Resource Coordination

## 2. Purpose and objectives

Prevent conflicting synthetic reservations.

## 3. Problem addressed

Concurrent decisions can reserve one resource twice.

## 4. Functional responsibilities

**Service boundary.** M12 retains decision rationale.

- Synthetic emergency resource registry.
- Resource availability tracking.
- Simulated assignment creation.
- Assignment reservation and acknowledgement.
- Assignment lifecycle management.
- Concurrent reservation protection.
- Resource status history.

## 5. Explicit exclusions

Do not implement autonomous dispatch or real-world vehicle routing instructions.

## 6. Actors and authorized users

Authorized simulated dispatchers and responders. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M13-001** — Synthetic emergency resource registry. The registry labels the resource as simulated.
- **FR-M13-002** — Resource availability tracking. The current view reflects the last accepted change.
- **FR-M13-003** — Simulated assignment creation. One simulated assignment exists and no real resource is contacted.
- **FR-M13-004** — Assignment reservation and acknowledgement. Reservation and acknowledgement remain distinct.
- **FR-M13-005** — Assignment lifecycle management. The previous valid state is retained.
- **FR-M13-006** — Concurrent reservation protection. Exactly one conflicting reservation succeeds.
- **FR-M13-007** — Resource status history. Both changes identify the responsible actor.

## 8. Mandatory implementation prerequisites

M12.

## 9. Optional runtime integrations

M16 may show simulated communications.

## 10. Backend components and proposed files

Under `backend/apps/resource_coordination/` use `__init__.py`, `apps.py`, `services.py` (reserve_resource), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/resource-coordination/` propose `components/ReservationPanel.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Provide `pages/` for the full workflow.

## 12. Database entity ownership

resources, resource_status_events, assignments. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — resources, resource_status_events, assignments. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Register synthetic resource, update availability, reserve, acknowledge, release and inspect history. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `reserve_resource`, `acknowledge_assignment`, `release_resource`.

Event boundary — ResourceReserved, AssignmentChanged. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Available → reserved → acknowledged → released. Reject conflicting reservations atomically.

## 16. Input validation and error handling

Check reviewed context, current availability and legal transition. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- One synthetic resource cannot receive conflicting active reservations.
- Invalid state transitions are rejected.
- Assignment decisions remain auditable.
- No actual emergency resource is contacted or dispatched.

## 18. Failure handling and recovery behavior

Roll back losing reservation, refresh availability and surface a conflict without automatic reassignment.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). No case has run.

- **TC-M13-001** (FR-M13-001) — Register a synthetic resource. **AC-M13-001** — The registry labels the resource as simulated.
- **TC-M13-002** (FR-M13-002) — Change availability and reload. **AC-M13-002** — The current view reflects the last accepted change.
- **TC-M13-003** (FR-M13-003) — Create an assignment from a reviewed decision. **AC-M13-003** — One simulated assignment exists and no real resource is contacted.
- **TC-M13-004** (FR-M13-004) — Reserve and then acknowledge a fixture assignment. **AC-M13-004** — Reservation and acknowledgement remain distinct.
- **TC-M13-005** (FR-M13-005) — Attempt an invalid lifecycle transition. **AC-M13-005** — The previous valid state is retained.
- **TC-M13-006** (FR-M13-006) — Race two reservations for one available resource. **AC-M13-006** — Exactly one conflicting reservation succeeds.
- **TC-M13-007** (FR-M13-007) — Read history after reservation and release. **AC-M13-007** — Both changes identify the responsible actor.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D02, D05, D06.
- [ ] Verify prerequisites, owner access and ReservationPanel workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-058, API-059, API-060, API-061, API-062, API-063 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
