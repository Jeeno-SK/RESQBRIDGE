# M17 — External Integration Adapters

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## 1. Module identifier and name

M17 — External Integration Adapters

## 2. Purpose and objectives

Exercise integration contracts using isolated mock adapters.

## 3. Problem addressed

A healthy mock may be mistaken for verified external connectivity.

## 4. Functional responsibilities

**Service boundary.** Mock adapters only.

- Define integration adapter interfaces.
- Provide mock integration implementations.
- Validate external payload formats.
- Maintain integration configuration metadata.
- Record synthetic integration attempts.
- Support timeout and failure simulation.
- Provide integration health information.

## 5. Explicit exclusions

Do not connect to real emergency systems during prototype development.

## 6. Actors and authorized users

Authorized simulation operators. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M17-001** — Define integration adapter interfaces. Each exposes the approved interface.
- **FR-M17-002** — Provide mock integration implementations. All synthetic calls finish without real network access.
- **FR-M17-003** — Validate external payload formats. Validation fails before invocation.
- **FR-M17-004** — Maintain integration configuration metadata. Activation is refused and mock mode remains isolated.
- **FR-M17-005** — Record synthetic integration attempts. An attempt references its mock context without secrets.
- **FR-M17-006** — Support timeout and failure simulation. Each returns the corresponding controlled failure.
- **FR-M17-007** — Provide integration health information. Health identifies the mock and never claims official verification.

## 8. Mandatory implementation prerequisites

M04, M13, M14, M16.

## 9. Optional runtime integrations

Only approved mock implementations.

## 10. Backend components and proposed files

Under `backend/apps/integration_adapters/` use `__init__.py`, `apps.py`, `services.py` (validate_mock_input), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/integration-adapters/` propose `components/MockHealth.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Embed the component without a dedicated route.

## 12. Database entity ownership

integration_configs, external_references, integration_attempts. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — integration_configs, external_references, integration_attempts. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Inspect mock health, manage mock configuration, run synthetic validation and inspect attempts. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `validate_mock_input`, `invoke_mock`, `select_health`.

Event boundary — MockAttemptRecorded. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Validate isolated configuration → check input → run mock → record outcome and health.

## 16. Input validation and error handling

Reject real adapter selection, malformed fixtures and unsafe destinations. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Mock adapters operate without external credentials.
- Integration failures are handled predictably.
- Unauthorized real adapters cannot be enabled.
- No official integration is represented as verified without evidence.

## 18. Failure handling and recovery behavior

Record synthetic timeout or failure without falling back to a real service.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). No case has run.

- **TC-M17-001** (FR-M17-001) — Run the same contract check on mock implementations. **AC-M17-001** — Each exposes the approved interface.
- **TC-M17-002** (FR-M17-002) — Run mocks without credentials. **AC-M17-002** — All synthetic calls finish without real network access.
- **TC-M17-003** (FR-M17-003) — Pass a malformed synthetic payload. **AC-M17-003** — Validation fails before invocation.
- **TC-M17-004** (FR-M17-004) — Attempt to activate a real adapter. **AC-M17-004** — Activation is refused and mock mode remains isolated.
- **TC-M17-005** (FR-M17-005) — Inspect a synthetic attempt. **AC-M17-005** — An attempt references its mock context without secrets.
- **TC-M17-006** (FR-M17-006) — Force a timeout and a deterministic failure. **AC-M17-006** — Each returns the corresponding controlled failure.
- **TC-M17-007** (FR-M17-007) — Read health after mock recovery. **AC-M17-007** — Health identifies the mock and never claims official verification.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D03, D06, D09.
- [ ] Verify prerequisites, owner access and MockHealth workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-079, API-080, API-081, API-082, API-083 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
