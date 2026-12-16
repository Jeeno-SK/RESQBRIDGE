# M06 — Multilingual Voice and AI Assistance

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## 1. Module identifier and name

M06 — Multilingual Voice and AI Assistance

## 2. Purpose and objectives

Offer optional language assistance while preserving source evidence.

## 3. Problem addressed

Transcription or translation errors may look authoritative.

## 4. Functional responsibilities

**Service boundary.** No writes to incident or coordination decisions.

- Optional voice transcription.
- Optional translation.
- Structured information extraction.
- Source-linked suggestions.
- Human review and rejection.
- Provider abstraction.
- Mock and disabled provider support.
- AI failure handling.
- AI suggestion auditing.

## 5. Explicit exclusions

Do not perform autonomous medical diagnosis, emergency dispatch or real-world intervention recommendations.

## 6. Actors and authorized users

Consenting reporters and authorized reviewers. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M06-001** — Optional voice transcription. A draft transcript refers to the clip.
- **FR-M06-002** — Optional translation. The review view retains both source and draft.
- **FR-M06-003** — Structured information extraction. Candidate values appear without changing the source.
- **FR-M06-004** — Source-linked suggestions. The draft label and source are visible.
- **FR-M06-005** — Human review and rejection. Both outcomes are distinct and no incident decision changes.
- **FR-M06-006** — Provider abstraction. The review workflow consumes the same suggestion interface.
- **FR-M06-007** — Mock and disabled provider support. Reporting succeeds with zero provider calls.
- **FR-M06-008** — AI failure handling. A failed job is visible and manual reporting still succeeds.
- **FR-M06-009** — AI suggestion auditing. The decision is attributable without exposing raw input.

## 8. Mandatory implementation prerequisites

M03, M05.

## 9. Optional runtime integrations

Disabled or mock provider by default. M08 can consume reviewed suggestions later.

## 10. Backend components and proposed files

Under `backend/apps/ai_assistance/` use `__init__.py`, `apps.py`, `services.py` (start_job), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/ai-assistance/` propose `components/SuggestionReview.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Embed the component without a dedicated route.

## 12. Database entity ownership

ai_jobs, ai_suggestions. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — ai_jobs, ai_suggestions. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Request assistance, review source and suggestion, accept or reject suggestion. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `start_job`, `select_source`, `review_suggestion`.

Event boundary — SuggestionReady, SuggestionReviewed. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Request → draft candidate → human review → accept or reject. Acceptance only updates suggestion status.

## 16. Input validation and error handling

Check source access, provider approval and review authority. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Core reporting works when AI is disabled.
- AI suggestions remain distinguishable from verified information.
- Authorized reviewers can accept or reject suggestions.
- Provider failures do not block reporting.
- AI cannot directly change authoritative incident or coordination decisions.

## 18. Failure handling and recovery behavior

Mark unavailable jobs failed and continue manual reporting without provider output.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). No case has run.

- **TC-M06-001** (FR-M06-001) — Transcribe a synthetic clip with the mock provider. **AC-M06-001** — A draft transcript refers to the clip.
- **TC-M06-002** (FR-M06-002) — Translate a Tamil fixture into English. **AC-M06-002** — The review view retains both source and draft.
- **TC-M06-003** (FR-M06-003) — Extract fields from a synthetic description. **AC-M06-003** — Candidate values appear without changing the source.
- **TC-M06-004** (FR-M06-004) — Inspect a pending suggestion alongside reviewed information. **AC-M06-004** — The draft label and source are visible.
- **TC-M06-005** (FR-M06-005) — Accept one suggestion and reject another as reviewer. **AC-M06-005** — Both outcomes are distinct and no incident decision changes.
- **TC-M06-006** (FR-M06-006) — Swap the mock provider for an approved test substitute. **AC-M06-006** — The review workflow consumes the same suggestion interface.
- **TC-M06-007** (FR-M06-007) — Disable all providers and submit a report. **AC-M06-007** — Reporting succeeds with zero provider calls.
- **TC-M06-008** (FR-M06-008) — Simulate a provider timeout. **AC-M06-008** — A failed job is visible and manual reporting still succeeds.
- **TC-M06-009** (FR-M06-009) — Review a suggestion and inspect the audit trail. **AC-M06-009** — The decision is attributable without exposing raw input.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D02, D04, D08.
- [ ] Verify prerequisites, owner access and SuggestionReview workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-023, API-024, API-025, API-026 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
