# M11 — Verified Volunteer Coordination

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## 1. Module identifier and name

M11 — Verified Volunteer Coordination

## 2. Purpose and objectives

Limit simulated tasks to eligible verified adults.

## 3. Problem addressed

Expired or suspended eligibility can invalidate earlier assignments.

## 4. Functional responsibilities

**Service boundary.** M16 simulates delivery. M01 owns accounts.

- Simulated adult volunteer registration.
- Qualification and verification records.
- Administrative approval.
- Volunteer availability.
- Simulated task assignment.
- Task acknowledgement and cancellation.
- Verification expiry and suspension.

## 5. Explicit exclusions

Do not recruit minors for emergency intervention or coordinate real-world rescue activities.

## 6. Actors and authorized users

Synthetic adult volunteers, administrators and simulated coordinators. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M11-001** — Simulated adult volunteer registration. Only the adult fixture can progress to verification.
- **FR-M11-002** — Qualification and verification records. The profile remains ineligible.
- **FR-M11-003** — Administrative approval. Only the administrative action succeeds.
- **FR-M11-004** — Volunteer availability. The profile leaves the eligible list.
- **FR-M11-005** — Simulated task assignment. Only the verified available profile receives a synthetic task and no real notification occurs.
- **FR-M11-006** — Task acknowledgement and cancellation. Both actions appear in the audit trail.
- **FR-M11-007** — Verification expiry and suspension. Neither can receive assignments.

## 8. Mandatory implementation prerequisites

M01, M07, M12, M16.

## 9. Optional runtime integrations

No real notification provider. M16 simulation only.

## 10. Backend components and proposed files

Under `backend/apps/volunteer_coordination/` use `__init__.py`, `apps.py`, `services.py` (verify_profile), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/volunteer-coordination/` propose `components/TaskBoard.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Provide `pages/` for the full workflow.

## 12. Database entity ownership

volunteer_profiles, qualifications, volunteer_tasks. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — volunteer_profiles, qualifications, volunteer_tasks. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Register profile, review qualifications, update availability, assign, acknowledge or cancel task. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `verify_profile`, `check_eligibility`, `assign_task`, `cancel_task`.

Event boundary — EligibilityChanged, VolunteerTaskChanged. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Register → verify → approve → check availability → assign simulated task → acknowledge or cancel.

## 16. Input validation and error handling

Recheck adult eligibility, suspension and expiry at assignment. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Unverified volunteers cannot receive simulated assignments.
- Suspended or expired profiles are excluded.
- Task lifecycle changes are audited.
- No real volunteer notification or deployment occurs.

## 18. Failure handling and recovery behavior

Block assignment on missing evidence. Flag pending tasks for review after eligibility changes.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). No case has run.

- **TC-M11-001** (FR-M11-001) — Register synthetic adult and underage fixtures. **AC-M11-001** — Only the adult fixture can progress to verification.
- **TC-M11-002** (FR-M11-002) — Omit required verification evidence. **AC-M11-002** — The profile remains ineligible.
- **TC-M11-003** (FR-M11-003) — Approve a profile as an administrator and try an ordinary-user approval. **AC-M11-003** — Only the administrative action succeeds.
- **TC-M11-004** (FR-M11-004) — Mark a verified profile unavailable. **AC-M11-004** — The profile leaves the eligible list.
- **TC-M11-005** (FR-M11-005) — Assign a simulated task and attempt an unverified assignment. **AC-M11-005** — Only the verified available profile receives a synthetic task and no real notification occurs.
- **TC-M11-006** (FR-M11-006) — Acknowledge one task and cancel another. **AC-M11-006** — Both actions appear in the audit trail.
- **TC-M11-007** (FR-M11-007) — Expire one profile and suspend another. **AC-M11-007** — Neither can receive assignments.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D02, D03, D04.
- [ ] Verify prerequisites, owner access and TaskBoard workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-047, API-048, API-049, API-050, API-051, API-052, API-053 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
