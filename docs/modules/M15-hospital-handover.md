# M15 — Structured Hospital Handover

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## 1. Module identifier and name

M15 — Structured Hospital Handover

## 2. Purpose and objectives

Keep synthetic handovers versioned and recipient-scoped.

## 3. Problem addressed

Delivery attempts and clinical handover acknowledgements can be confused.

## 4. Functional responsibilities

**Service boundary.** M16 owns transport. M15 owns handover acknowledgement.

- Prepare structured synthetic handover records.
- Reference incident and victim records.
- Reference simulated resource assignments.
- Associate the intended synthetic hospital.
- Version handover content.
- Record simulated sending and acknowledgement.
- Preserve amendment history.

## 5. Explicit exclusions

Do not transmit real patient data or provide clinical recommendations.

## 6. Actors and authorized users

Authorized preparers and intended synthetic hospital coordinators. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M15-001** — Prepare structured synthetic handover records. No transmission occurs during preparation.
- **FR-M15-002** — Reference incident and victim records. The invalid handover is rejected.
- **FR-M15-003** — Reference simulated resource assignments. The inconsistent draft cannot be sent.
- **FR-M15-004** — Associate the intended synthetic hospital. The unintended recipient receives no content.
- **FR-M15-005** — Version handover content. The prior version is still retrievable.
- **FR-M15-006** — Record simulated sending and acknowledgement. Failure stays visible and sending alone never implies acknowledgement.
- **FR-M15-007** — Preserve amendment history. Both amendments link to their earlier versions.

## 8. Mandatory implementation prerequisites

M09, M13, M14, M16.

## 9. Optional runtime integrations

M18 may read approved aggregate inputs later.

## 10. Backend components and proposed files

Under `backend/apps/hospital_handover/` use `__init__.py`, `apps.py`, `services.py` (prepare_handover), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/hospital-handover/` propose `components/HandoverEditor.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Provide `pages/` for the full workflow.

## 12. Database entity ownership

handovers, handover_versions, handover_acknowledgements. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — handovers, handover_versions, handover_acknowledgements. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Prepare, amend, inspect, simulate sending and acknowledge a version. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `prepare_handover`, `amend_version`, `record_acknowledgement`.

Event boundary — HandoverPrepared, HandoverAcknowledged. Consume M16 delivery outcomes. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Validate references → prepare version → request M16 simulation → sent or failed → explicit recipient acknowledgement. Amend as a new version.

## 16. Input validation and error handling

Check incident, victim, assignment, destination and version scope together. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Handover references are valid.
- Previous versions remain traceable.
- Sending and acknowledgement remain separate states.
- Unauthorized recipients cannot access handover information.
- Failed simulated delivery is not represented as successful.

## 18. Failure handling and recovery behavior

Keep failed sends visible. Retry the same version through M16 and reject mismatched acknowledgements.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). No case has run.

- **TC-M15-001** (FR-M15-001) — Prepare a synthetic draft. **AC-M15-001** — No transmission occurs during preparation.
- **TC-M15-002** (FR-M15-002) — Mix a victim and unrelated incident. **AC-M15-002** — The invalid handover is rejected.
- **TC-M15-003** (FR-M15-003) — Reference an unrelated assignment. **AC-M15-003** — The inconsistent draft cannot be sent.
- **TC-M15-004** (FR-M15-004) — Request the record as a different hospital. **AC-M15-004** — The unintended recipient receives no content.
- **TC-M15-005** (FR-M15-005) — Amend a prepared version. **AC-M15-005** — The prior version is still retrievable.
- **TC-M15-006** (FR-M15-006) — Simulate failure then send successfully and acknowledge separately. **AC-M15-006** — Failure stays visible and sending alone never implies acknowledgement.
- **TC-M15-007** (FR-M15-007) — Compare history after two amendments. **AC-M15-007** — Both amendments link to their earlier versions.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D01, D04, D05, D06.
- [ ] Verify prerequisites, owner access and HandoverEditor workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-069, API-070, API-071, API-072, API-073, API-074 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).

Hospital-side reads require active coordinator membership, same organization, exact facility grant and authorized recipient scope. Return only recipient-scoped handover data. Acknowledgement also requires current handover version, intended delivered recipient and an eligible simulated delivery. Deny without effects if any predicate fails.

Hospital access requires an active organization membership, authorized hospital coordinator role and an explicit grant to the exact facility in the same organization. Deny on any failed check. SC-11 approves E48 under M14.

M14 owns issuance and revocation. Require an authorized organization administrator, validate active coordinator membership and matching hospital organization, and commit the grant change and redacted M02 audit through owner services in one transaction. Serialize concurrent changes and allow one active hospital/membership pair. Revoke once without deleting history. Hospital-side operations check current membership, coordinator role, same organization and exact active grant, then deny when any condition fails.
