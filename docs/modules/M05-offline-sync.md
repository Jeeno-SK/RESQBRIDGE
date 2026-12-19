# M05 — Offline Synchronization

**Approved for the M05 development profile. Owner acceptance tracked separately.**

The [approved offline policy](../security/DECISIONS.md#approved-m05-offline-policy)
governs retention, retry limits, proof loss and the API-015 amendment.

## 1. Module identifier and name

M05 — Offline Synchronization

## 2. Purpose and objectives

Preserve eligible drafts through connectivity loss.

## 3. Problem addressed

A local save can be mistaken for delivery or replayed twice.

## 4. Functional responsibilities

**Service boundary.** M03 owns report creation and receipt.

- IndexedDB-backed report drafts.
- Persistent submission queue.
- Synchronization lifecycle.
- Retry handling.
- Duplicate submission prevention.
- Interrupted synchronization recovery.
- Expired-session handling.
- Local data expiry and deletion.
- Clear offline and server receipt indicators.

## 5. Explicit exclusions

Only explicitly approved reporting operations may be available offline.

Do not guarantee emergency delivery or cache privileged dashboards.

## 6. Actors and authorized users

Witnesses using approved reporting operations. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M05-001** — IndexedDB-backed report drafts. The original draft reopens with its content intact.
- **FR-M05-002** — Persistent submission queue. One queued item retains its original UUID.
- **FR-M05-003** — Synchronization lifecycle. Each of the six states has a distinct visible label.
- **FR-M05-004** — Retry handling. Every attempt carries the original UUID.
- **FR-M05-005** — Duplicate submission prevention. The receipt refers to one original report.
- **FR-M05-006** — Interrupted synchronization recovery. Recovery finds the existing report without duplicating it.
- **FR-M05-007** — Expired-session handling. Replay pauses without marking success or bypassing authorization.
- **FR-M05-008** — Local data expiry and deletion. Expired content is removed under policy and cannot be sent.
- **FR-M05-009** — Clear offline and server receipt indicators. No queued item claims delivery and no privileged dashboard is cached.

## 8. Mandatory implementation prerequisites

M03, M04.

## 9. Optional runtime integrations

No AI or privileged dashboard integration.

## 10. Backend components and proposed files

Under `backend/apps/offline_sync/` use `__init__.py`, `apps.py`, `services.py` (check_idempotency), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Reuse M03 HTTP routes instead of duplicating views.

## 11. Frontend components and proposed files

Under `frontend/src/features/offline-sync/` propose `components/QueueStatus.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `queue.ts` and `storage.ts` with Dexie and M03’s client. Use `schemas.ts` for client validation. Embed the component without a dedicated route.

## 12. Database entity ownership

idempotency_records. Client synchronization records reside separately in IndexedDB. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — idempotency_records. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Reuse M03 submission and receipt operations. No separate report write endpoint. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed client services — `enqueue_local`, `resume_submission`. Server service — `check_idempotency`.

Event boundary — Local queue changes and M03 receipt outcomes. No second receipt issuer. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Draft → Queued → Synchronizing → Server received only with proof. Failure → Failed → Queued when eligible. Expired items cannot replay.

## 16. Input validation and error handling

Check allowed operation, UUID, expiry and renewed authorization before retry. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Drafts survive an application reload.
- Queued reports retain their original client UUID.
- Interrupted synchronization does not create duplicates.
- Local persistence is never presented as successful delivery.
- Expired or unauthorized operations fail safely.

## 18. Failure handling and recovery behavior

Resume interrupted work with the original UUID. Pause on session loss. Surface storage failure and delete expired local content under policy.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures and apply the [test plan](../TEST_PLAN.md).
See the [M05 acceptance record](../deployment/M05_ACCEPTANCE.md) for execution evidence.

- **TC-M05-001** (FR-M05-001) — Save an IndexedDB draft and reload. **AC-M05-001** — The original draft reopens with its content intact.
- **TC-M05-002** (FR-M05-002) — Queue offline then restart the client. **AC-M05-002** — One queued item retains its original UUID.
- **TC-M05-003** (FR-M05-003) — Exercise draft, queue, sync, receipt, failure and expiry paths. **AC-M05-003** — Each of the six states has a distinct visible label.
- **TC-M05-004** (FR-M05-004) — Retry after a transient error. **AC-M05-004** — Every attempt carries the original UUID.
- **TC-M05-005** (FR-M05-005) — Replay an acknowledged submission. **AC-M05-005** — The receipt refers to one original report.
- **TC-M05-006** (FR-M05-006) — Interrupt after server commit and resume. **AC-M05-006** — Recovery finds the existing report without duplicating it.
- **TC-M05-007** (FR-M05-007) — Expire authorization during replay. **AC-M05-007** — Replay pauses without marking success or bypassing authorization.
- **TC-M05-008** (FR-M05-008) — Advance the fixture clock past approved expiry and run cleanup. **AC-M05-008** — Expired content is removed under policy and cannot be sent.
- **TC-M05-009** (FR-M05-009) — Compare queued and received views while offline. **AC-M05-009** — No queued item claims delivery and no privileged dashboard is cached.

## 20. Completion checklist and unresolved decisions

- [x] Approve the M05 service boundary, SC-03 and applicable D04, D05 and D07 decisions.
- [ ] Verify prerequisites, owner access and QueueStatus workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) reuse M03 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).

The anonymous client generates 32 random bytes using a cryptographically secure generator before submission and retains the proof for the retry window in client memory or approved protected storage outside IndexedDB. Send it only over HTTPS in X-Receipt-Proof. The server assigns the configured synthetic intake organization and stores only a scoped keyed SHA-256 verifier. Never echo proof or expose it in URLs, telemetry or logs. Retry with the same UUID, canonical payload and original proof. With valid unrevoked proof, return the existing receipt after a lost response. Changed content conflicts. Missing or invalid proof reveals no report state. Rotation requires valid existing proof and a new independently generated client proof in X-New-Receipt-Proof. Serialize rotation and reject reuse. If both proof and response are lost, fail closed. Separate recovery without proof requires owner approval.
