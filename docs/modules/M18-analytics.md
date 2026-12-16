# M18 — Road Accident Analytics

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## 1. Module identifier and name

M18 — Road Accident Analytics

## 2. Purpose and objectives

Explain aggregate simulated performance with reproducible definitions.

## 3. Problem addressed

Aggregates may leak private data or imply real emergency outcomes.

## 4. Functional responsibilities

**Service boundary.** Read-only aggregation.

- Aggregate synthetic incident statistics.
- Analyze simulated workflow durations.
- Report duplicate reconciliation outcomes.
- Report communication failure statistics.
- Analyze simulated coordination performance.
- Provide authorized dashboard visualizations.
- Preserve metric definitions and limitations.

## 5. Explicit exclusions

Do not expose personally identifiable information or individual victim locations in analytics.

## 6. Actors and authorized users

Authorized analysts and scoped dashboard readers. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M18-001** — Aggregate synthetic incident statistics. Count matches two then zero with no fabricated data.
- **FR-M18-002** — Analyze simulated workflow durations. Computed durations match the known intervals.
- **FR-M18-003** — Report duplicate reconciliation outcomes. Results match the approved fixture definitions.
- **FR-M18-004** — Report communication failure statistics. The failure count equals one.
- **FR-M18-005** — Analyze simulated coordination performance. Its label explicitly limits it to synthetic performance.
- **FR-M18-006** — Provide authorized dashboard visualizations. Only authorized aggregates appear without personal details or victim locations.
- **FR-M18-007** — Preserve metric definitions and limitations. Definition and limitations are available for every displayed metric.

## 8. Mandatory implementation prerequisites

M07, M12, M15, M16.

## 9. Optional runtime integrations

Approved read-only projections if available.

## 10. Backend components and proposed files

Under `backend/apps/analytics/` use `__init__.py`, `apps.py`, `services.py` (select_metrics), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `metrics.py` for calculations. No local model or migrations proposed. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/analytics/` propose `components/MetricsDashboard.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Keep the reader view scoped to returned data. Provide `pages/` for the full workflow.

## 12. Database entity ownership

None. Read-only. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — read-only selectors, no persistent table. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Read synthetic metrics, definitions and limitations. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `select_metrics`, `calculate_durations`, `describe_metric`.

Event boundary — Read-only selectors. No mutation event proposed. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Scope approved inputs → aggregate → compare definitions → display synthetic labels.

## 16. Input validation and error handling

Reject unsupported dimensions and prevent disclosure of identity or individual locations. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Metrics match known synthetic fixtures.
- Empty datasets are handled correctly.
- Unauthorized data is excluded.
- Simulated performance is not presented as measured real-world emergency performance.

## 18. Failure handling and recovery behavior

Distinguish empty data from failed reads. Suppress incomplete results rather than implying zero performance.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). No case has run.

- **TC-M18-001** (FR-M18-001) — Aggregate two scoped incidents then an empty dataset. **AC-M18-001** — Count matches two then zero with no fabricated data.
- **TC-M18-002** (FR-M18-002) — Compare fixture start and end times. **AC-M18-002** — Computed durations match the known intervals.
- **TC-M18-003** (FR-M18-003) — Aggregate a linked and reversed pair. **AC-M18-003** — Results match the approved fixture definitions.
- **TC-M18-004** (FR-M18-004) — Count one failed communication among successful ones. **AC-M18-004** — The failure count equals one.
- **TC-M18-005** (FR-M18-005) — Review a simulated coordination metric. **AC-M18-005** — Its label explicitly limits it to synthetic performance.
- **TC-M18-006** (FR-M18-006) — Open analytics with mixed organization fixtures. **AC-M18-006** — Only authorized aggregates appear without personal details or victim locations.
- **TC-M18-007** (FR-M18-007) — Inspect each metric’s explanatory view. **AC-M18-007** — Definition and limitations are available for every displayed metric.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D01, D04, D10.
- [ ] Verify prerequisites, owner access and MetricsDashboard workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-084 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
