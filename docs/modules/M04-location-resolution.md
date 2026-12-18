# M04 — Road-Location Resolution

**Approved MVP scope**

## 1. Module identifier and name

M04 — Road-Location Resolution

## 2. Purpose and objectives

Represent uncertain road locations without inventing precision.

## 3. Problem addressed

Device location can be unavailable or conflict with manually supplied evidence.

## 4. Functional responsibilities

**Service boundary.** M03 retains original location evidence.

- Validate geographic coordinates.
- Preserve location source and accuracy.
- Support manually selected locations.
- Represent uncertain or incomplete locations.
- Normalize location observations.
- Support authorized correction and resolution.
- Provide location information to incident reconciliation.

## 5. Explicit exclusions

Do not automatically identify or publicly track individuals.

## 6. Actors and authorized users

Witnesses provide original observations through M03. Active dispatchers
normalize and review observations linked to reports in their organization.

## 7. Functional requirements with unique identifiers

- **FR-M04-001** — Validate geographic coordinates. Both invalid inputs are rejected.
- **FR-M04-002** — Preserve location source and accuracy. Source and uncertainty remain visible.
- **FR-M04-003** — Support manually selected locations. A manual observation is accepted with its source.
- **FR-M04-004** — Represent uncertain or incomplete locations. Reporting remains possible with no invented point.
- **FR-M04-005** — Normalize location observations. The normalized result is stable and the original is retained.
- **FR-M04-006** — Support authorized correction and resolution. Only the reviewed correction is recorded with its original reference.
- **FR-M04-007** — Provide location information to incident reconciliation. Its source and uncertainty match the reviewed observation.

## 8. Mandatory implementation prerequisites

M03.

## 9. Optional runtime integrations

M07 may consume resolutions later.

## 10. Backend components and proposed files

Under `backend/apps/location_resolution/` use `__init__.py`, `apps.py`, `services.py` (normalize_observation), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/location-resolution/` propose `components/LocationPicker.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Embed the component without a dedicated route.

## 12. Database entity ownership

location_observations, location_resolutions. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — location_observations, location_resolutions. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Record observation, inspect provenance, submit reviewed resolution. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `normalize_observation`, `resolve_location`, `select_resolution`.

Event boundary — LocationObserved, LocationReviewed. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Capture source → validate or mark incomplete → normalize → review while retaining the original.

## 16. Input validation and error handling

Reject nonfinite and out-of-range coordinates. Preserve unknown accuracy. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Invalid coordinates are rejected.
- Location uncertainty remains visible.
- Reporting remains possible when geolocation is unavailable.
- Original observations remain traceable.
- No fabricated location is generated when evidence is insufficient.

## 18. Failure handling and recovery behavior

Offer manual or incomplete reporting after location denial. Keep prior evidence when correction fails.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md) and see
the [M04 acceptance evidence](../deployment/M04_ACCEPTANCE.md).

- **TC-M04-001** (FR-M04-001) — Submit out-of-range latitude and longitude. **AC-M04-001** — Both invalid inputs are rejected.
- **TC-M04-002** (FR-M04-002) — Normalize a sourced observation with accuracy. **AC-M04-002** — Source and uncertainty remain visible.
- **TC-M04-003** (FR-M04-003) — Deny geolocation and select a point manually. **AC-M04-003** — A manual observation is accepted with its source.
- **TC-M04-004** (FR-M04-004) — Submit an incomplete location without coordinates. **AC-M04-004** — Reporting remains possible with no invented point.
- **TC-M04-005** (FR-M04-005) — Normalize the same observation twice. **AC-M04-005** — The normalized result is stable and the original is retained.
- **TC-M04-006** (FR-M04-006) — Correct a location as a reviewer then try an unauthorized edit. **AC-M04-006** — Only the reviewed correction is recorded with its original reference.
- **TC-M04-007** (FR-M04-007) — Read a resolution through the reconciliation selector. **AC-M04-007** — Its source and uncertainty match the reviewed observation.

## 20. Completion checklist and unresolved decisions

- [x] Approve the service boundary and the [API amendment](../security/DECISIONS.md#approved-m04-api-amendment).
- [x] Verify prerequisites, owner access and the location workflow against approved contracts.
- [x] Run local mapped cases and required regression checks. See the [acceptance evidence](../deployment/M04_ACCEPTANCE.md).

Baseline [REST operations](../api/OPERATIONS.md) API-020, API-021, API-022 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
