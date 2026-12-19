# M08 — Scene Hazard Intelligence

**Approved for the `m08` development profile. Owner acceptance tracked separately.**

## 1. Module identifier and name

M08 — Scene Hazard Intelligence

## 2. Purpose and objectives

Show reported hazards with explicit review status.

## 3. Problem addressed

Conflicting accounts can otherwise appear to be confirmed facts.

## 4. Functional responsibilities

**Service boundary.** M03 retains raw witness observations.

- Record reported scene hazards.
- Preserve observation sources and timestamps.
- Distinguish reported and reviewed information.
- Support authorized correction.
- Present hazard information to authorized simulated coordinators.
- Optionally consume reviewed AI suggestions when M06 becomes available.

## 5. Explicit exclusions

Do not generate dangerous rescue instructions or automatically direct witnesses into hazardous situations.

## 6. Actors and authorized users

Authorized simulated coordinators and reviewers. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M08-001** — Record reported scene hazards. Both are independently retrievable.
- **FR-M08-002** — Preserve observation sources and timestamps. Source and original timestamp remain intact.
- **FR-M08-003** — Distinguish reported and reviewed information. Only the reviewed observation bears the review label.
- **FR-M08-004** — Support authorized correction. Correction history remains linked to the original.
- **FR-M08-005** — Present hazard information to authorized simulated coordinators. Only the authorized view returns hazards.
- **FR-M08-006** — Optionally consume reviewed AI suggestions when M06 becomes available. Manual review succeeds without an AI call.

## 8. Mandatory implementation prerequisites

M07.

## 9. Optional runtime integrations

M06 reviewed suggestions only. AI remains optional.

## 10. Backend components and proposed files

Under `backend/apps/hazard_intelligence/` use `__init__.py`, `apps.py`, `services.py` (record_hazard), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/hazard-intelligence/` propose `components/HazardList.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Embed the component without a dedicated route.

## 12. Database entity ownership

hazard_observations. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — hazard_observations. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Record hazard, list observations, review or correct a hazard. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `record_hazard`, `review_hazard`, `select_hazards`.

Event boundary — HazardReported, HazardReviewed. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Reference incident → capture source and time → mark reported → review or append correction.

## 16. Input validation and error handling

Require attributable evidence and distinguish contradictory observations. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Hazard provenance is retained.
- Conflicting observations remain distinguishable.
- Unverified information is clearly identified.
- Functionality remains available without M06.

## 18. Failure handling and recovery behavior

Keep observations separate when unresolved and allow manual review when AI fails.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures and apply the [test plan](../TEST_PLAN.md).
See the [M08 acceptance record](../deployment/M08_ACCEPTANCE.md) for execution evidence.

- **TC-M08-001** (FR-M08-001) — Record two conflicting observations. **AC-M08-001** — Both are independently retrievable.
- **TC-M08-002** (FR-M08-002) — Inspect a recorded observation after review. **AC-M08-002** — Source and original timestamp remain intact.
- **TC-M08-003** (FR-M08-003) — Compare reported and reviewed hazards. **AC-M08-003** — Only the reviewed observation bears the review label.
- **TC-M08-004** (FR-M08-004) — Correct a report as an authorized reviewer. **AC-M08-004** — Correction history remains linked to the original.
- **TC-M08-005** (FR-M08-005) — Open the coordinator view inside and outside scope. **AC-M08-005** — Only the authorized view returns hazards.
- **TC-M08-006** (FR-M08-006) — Disable M06 and repeat manual hazard review. **AC-M08-006** — Manual review succeeds without an AI call.

## 20. Completion checklist and unresolved decisions

- [x] Approve the service boundary, additive reference projection, dedicated incident filter and `m08` scope with manual review.
- [ ] Verify prerequisites, owner access and HazardList workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-035, API-036, API-037 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
