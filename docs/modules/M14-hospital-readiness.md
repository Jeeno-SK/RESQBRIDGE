# M14 — Hospital Readiness

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## 1. Module identifier and name

M14 — Hospital Readiness

## 2. Purpose and objectives

Expose attributable simulated readiness with visible freshness.

## 3. Problem addressed

An old snapshot or missing value may look like confirmed capacity.

## 4. Functional responsibilities

**Service boundary.** Readiness does not select a facility.

- Synthetic hospital registry.
- Hospital capability records.
- Simulated readiness updates.
- Availability freshness indicators.
- Authorized hospital coordinator access.
- Readiness history.
- Read-only readiness information for authorized downstream workflows.

## 5. Explicit exclusions

Do not claim real-time hospital integration or automatically select a real treatment facility.

## 6. Actors and authorized users

Hospital coordinators and authorized simulated readers. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M14-001** — Synthetic hospital registry. Every entry is visibly synthetic.
- **FR-M14-002** — Hospital capability records. Only that hospital lists the capability.
- **FR-M14-003** — Simulated readiness updates. The new snapshot identifies the authorized actor.
- **FR-M14-004** — Availability freshness indicators. Stale and unknown are labeled separately and neither implies confirmed capacity.
- **FR-M14-005** — Authorized hospital coordinator access. The update is denied.
- **FR-M14-006** — Readiness history. Both remain in chronological history.
- **FR-M14-007** — Read-only readiness information for authorized downstream workflows. The view returns scoped data and offers no mutation.

## 8. Mandatory implementation prerequisites

M01, M12.

## 9. Optional runtime integrations

M15 may read readiness later.

## 10. Backend components and proposed files

Under `backend/apps/hospital_readiness/` use `__init__.py`, `apps.py`, `services.py` (record_snapshot), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/hospital-readiness/` propose `components/ReadinessPanel.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Provide `pages/` for the full workflow.

## 12. Database entity ownership

hospitals, hospital_capabilities, readiness_snapshots, hospital_access_grants. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — hospitals, hospital_capabilities, readiness_snapshots, hospital_access_grants. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Manage synthetic hospitals and capabilities, post snapshots, read readiness and history. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `record_snapshot`, `select_readiness`, `select_history`.

Event boundary — ReadinessUpdated. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Register synthetic hospital → submit snapshot → evaluate freshness at read time → show current, stale or unknown.

## 16. Input validation and error handling

Check hospital scope and snapshot time. Never infer availability from missing evidence. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Readiness updates are attributable to authorized users.
- Stale information is clearly identified.
- Unknown availability is not represented as confirmed capacity.
- Synthetic records cannot be confused with real hospital availability.

## 18. Failure handling and recovery behavior

Preserve history after write failure and mark uncertain status explicitly.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). No case has run.

- **TC-M14-001** (FR-M14-001) — Open a hospital registry fixture. **AC-M14-001** — Every entry is visibly synthetic.
- **TC-M14-002** (FR-M14-002) — Attach a capability to one hospital. **AC-M14-002** — Only that hospital lists the capability.
- **TC-M14-003** (FR-M14-003) — Update readiness as a coordinator. **AC-M14-003** — The new snapshot identifies the authorized actor.
- **TC-M14-004** (FR-M14-004) — Age a snapshot and compare with unknown availability. **AC-M14-004** — Stale and unknown are labeled separately and neither implies confirmed capacity.
- **TC-M14-005** (FR-M14-005) — Attempt an update outside the coordinator’s organization. **AC-M14-005** — The update is denied.
- **TC-M14-006** (FR-M14-006) — Submit two valid snapshots. **AC-M14-006** — Both remain in chronological history.
- **TC-M14-007** (FR-M14-007) — Read readiness through a downstream view. **AC-M14-007** — The view returns scoped data and offers no mutation.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D02, D04, D05.
- [ ] Verify prerequisites, owner access and ReadinessPanel workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-064, API-065, API-066, API-067, API-068, API-089, API-090 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).

Hospital access requires an active organization membership, authorized hospital coordinator role and an explicit grant to the exact facility in the same organization. Deny on any failed check. SC-11 approves E48 under M14.

M14 owns issuance and revocation. Require an authorized organization administrator, validate active coordinator membership and matching hospital organization, and commit the grant change and redacted M02 audit through owner services in one transaction. Serialize concurrent changes and allow one active hospital/membership pair. Revoke once without deleting history. Hospital-side operations check current membership, coordinator role, same organization and exact active grant, then deny when any condition fails.

M14 allows an active authorized organization administrator to provision a synthetic hospital in the server-resolved organization without a pre-existing facility grant. API-089 issues and API-090 revokes audited grants. Issue requires an active coordinator membership in the same organization and rejects a duplicate active pair. Revoke checks that the grant belongs to the path hospital and returns existing revocation without another mutation on authorized replay.
