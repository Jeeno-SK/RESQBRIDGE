# M00 — Project Infrastructure

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## 1. Module identifier and name

M00 — Project Infrastructure

## 2. Purpose and objectives

Make the prototype reproducible and safe before any domain starts.

## 3. Problem addressed

Environment drift and unsafe defaults can invalidate demonstrations.

## 4. Functional responsibilities

**Service boundary.** Shared infrastructure only. M16 handles communication.

- Establish the backend and frontend project foundations.
- Configure Django, React, TypeScript and Vite.
- Establish Docker Compose services.
- Configure PostgreSQL and PostGIS connectivity.
- Establish environment configuration and dependency management.
- Configure testing, linting, formatting and CI.
- Establish shared API error handling and request identifiers.
- Establish shared transactional outbox infrastructure.
- Establish simulation-only configuration safeguards.
- Provide application liveness and readiness checks.

## 5. Explicit exclusions

Do not implement domain-specific business functionality.

## 6. Actors and authorized users

Maintainers and CI operators. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M00-001** — Establish the backend and frontend project foundations. Both builds finish with identical resolved versions.
- **FR-M00-002** — Configure Django, React, TypeScript and Vite. The typed client renders the backend result without a connection error.
- **FR-M00-003** — Establish Docker Compose services. All required services reach their declared health states.
- **FR-M00-004** — Configure PostgreSQL and PostGIS connectivity. PostgreSQL responds and PostGIS matches the verified lock target.
- **FR-M00-005** — Establish environment configuration and dependency management. Unsafe startup is rejected and only the isolated build becomes ready.
- **FR-M00-006** — Configure testing, linting, formatting and CI. Foundational tests, formatting and type checks pass first and the violation fails CI.
- **FR-M00-007** — Establish shared API error handling and request identifiers. One request ID correlates the structured response and redacted log.
- **FR-M00-008** — Establish shared transactional outbox infrastructure. Only the committed event appears in the outbox.
- **FR-M00-009** — Establish simulation-only configuration safeguards. Startup or activation fails with zero outbound calls.
- **FR-M00-010** — Provide application liveness and readiness checks. Liveness remains observable and readiness reports unavailable.

## 8. Mandatory implementation prerequisites

None.

## 9. Optional runtime integrations

No domain consumers required.

## 10. Backend components and proposed files

`backend/common/` — `health.py`, `errors.py`, `outbox/` (models, migrations and services), `simulation.py`, `tests/`. Use `backend/config/settings.py`, `backend/config/urls.py`, `compose.yaml`, `compose.test.yaml`, `.env.example` and `.github/workflows/ci.yml` for startup and checks. Verify and lock the [stack](../DEPLOYMENT.md) in M00.

## 11. Frontend components and proposed files

`frontend/vite.config.ts`, `frontend/tsconfig.json`, `frontend/src/main.tsx`, `frontend/src/lib/api.ts` and `frontend/src/lib/tests/` cover startup and connectivity.

## 12. Database entity ownership

outbox_events. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — outbox_events, consumer_receipts. The last table is an [owner-approved addition](../database/SCHEMA_CHANGE_REGISTER.md). Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Read liveness and readiness. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `validate_environment`, `append_outbox`, `read_health`.

Event boundary — Committed outbox entries carry owner events. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Validate isolated configuration → connect PostgreSQL and verify PostGIS → expose readiness.

## 16. Input validation and error handling

Reject missing configuration and unsafe delivery settings. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Reproducible clean build.
- Successful database connectivity.
- Successful PostGIS extension verification.
- Working frontend and backend connectivity.
- Passing foundational tests.
- Unsafe simulation configuration rejected.

## 18. Failure handling and recovery behavior

Withhold readiness, correct configuration and rerun checks. Roll back outbox writes with failed transactions.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). No case has run.

- **TC-M00-001** (FR-M00-001) — Build twice from clean checkouts with the same locks. **AC-M00-001** — Both builds finish with identical resolved versions.
- **TC-M00-002** (FR-M00-002) — Launch Django and Vite and request health from React. **AC-M00-002** — The typed client renders the backend result without a connection error.
- **TC-M00-003** (FR-M00-003) — Start Compose against an empty test environment. **AC-M00-003** — All required services reach their declared health states.
- **TC-M00-004** (FR-M00-004) — Open a database connection and query the extension version. **AC-M00-004** — PostgreSQL responds and PostGIS matches the verified lock target.
- **TC-M00-005** (FR-M00-005) — Load an unsafe simulation setting then a valid isolated environment. **AC-M00-005** — Unsafe startup is rejected and only the isolated build becomes ready.
- **TC-M00-006** (FR-M00-006) — Run CI on the clean fixture then introduce a lint violation. **AC-M00-006** — Foundational tests, formatting and type checks pass first and the violation fails CI.
- **TC-M00-007** (FR-M00-007) — Trigger a validation error through the client. **AC-M00-007** — One request ID correlates the structured response and redacted log.
- **TC-M00-008** (FR-M00-008) — Commit one event and roll back another. **AC-M00-008** — Only the committed event appears in the outbox.
- **TC-M00-009** (FR-M00-009) — Request real delivery in prototype configuration. **AC-M00-009** — Startup or activation fails with zero outbound calls.
- **TC-M00-010** (FR-M00-010) — Disconnect the test database while the process runs. **AC-M00-010** — Liveness remains observable and readiness reports unavailable.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D03, D06, D09.
- [ ] Verify prerequisites, owner access and Health workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-001, API-002 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
