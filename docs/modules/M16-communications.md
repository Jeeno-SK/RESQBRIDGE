# M16 — Emergency Communications

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## 1. Module identifier and name

M16 — Emergency Communications

## 2. Purpose and objectives

Distinguish simulated message delivery from acknowledgement.

## 3. Problem addressed

Outbox retries may duplicate messages or create false success.

## 4. Functional responsibilities

**Service boundary.** M00 owns the outbox.

- Internal simulated message creation.
- Simulated delivery processing.
- Delivery attempt recording.
- Acknowledgement tracking.
- Retry and failure handling.
- Message lifecycle management.
- Integration with the foundational M00 outbox.

## 5. Explicit exclusions

Exclude shared outbox implementation (M00) and all real communication channels.

## 6. Actors and authorized users

Authorized simulated senders and recipients. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M16-001** — Internal simulated message creation. Only one message is queued.
- **FR-M16-002** — Simulated delivery processing. Sent and delivered appear separately with zero real calls.
- **FR-M16-003** — Delivery attempt recording. Both attempts are retained.
- **FR-M16-004** — Acknowledgement tracking. One logical acknowledgement is visible.
- **FR-M16-005** — Retry and failure handling. Failure remains visible without a false success.
- **FR-M16-006** — Message lifecycle management. Queued, sent, delivered, acknowledged and failed each have distinct labels.
- **FR-M16-007** — Integration with the foundational M00 outbox. One logical message exists and no external channel was used.

## 8. Mandatory implementation prerequisites

M01, M02, M07.

## 9. Optional runtime integrations

Later workflow modules may request simulated messages.

## 10. Backend components and proposed files

Under `backend/apps/communications/` use `__init__.py`, `apps.py`, `services.py` (queue_message), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/communications/` propose `components/DeliveryHistory.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Embed the component without a dedicated route.

## 12. Database entity ownership

messages, delivery_attempts, message_acknowledgements. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — messages, delivery_attempts, message_acknowledgements. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Create simulated message, inspect attempts, retry and acknowledge. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `queue_message`, `process_attempt`, `acknowledge_message`.

Event boundary — MessageDeliveryChanged, MessageAcknowledged through M00. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Queued → sent → delivered → acknowledged. Failed attempts remain visible before eligible retry.

## 16. Input validation and error handling

Validate recipient scope, event identity and allowed transition. Reject real channels. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Queued, sent, delivered, acknowledged and failed states remain distinct.
- Duplicate event processing does not duplicate messages.
- Failed delivery remains visible.
- No real SMS, email, emergency call or responder notification is sent.

## 18. Failure handling and recovery behavior

Deduplicate event replay and preserve attempt history. Stop on policy exhaustion.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). No case has run.

- **TC-M16-001** (FR-M16-001) — Create a simulated message twice from one event. **AC-M16-001** — Only one message is queued.
- **TC-M16-002** (FR-M16-002) — Simulate sending then delivery. **AC-M16-002** — Sent and delivered appear separately with zero real calls.
- **TC-M16-003** (FR-M16-003) — Run a failed attempt followed by a retry. **AC-M16-003** — Both attempts are retained.
- **TC-M16-004** (FR-M16-004) — Acknowledge a delivered message twice. **AC-M16-004** — One logical acknowledgement is visible.
- **TC-M16-005** (FR-M16-005) — Exhaust the proposed retry policy. **AC-M16-005** — Failure remains visible without a false success.
- **TC-M16-006** (FR-M16-006) — Walk the success path and a failure branch. **AC-M16-006** — Queued, sent, delivered, acknowledged and failed each have distinct labels.
- **TC-M16-007** (FR-M16-007) — Replay one committed M00 outbox event. **AC-M16-007** — One logical message exists and no external channel was used.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D03, D04, D06.
- [ ] Verify prerequisites, owner access and DeliveryHistory workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-075, API-076, API-077, API-078 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).


## Release-profile consumption

The full profile keeps M15 mandatory for `MessageDeliveryChanged`. The MVP
profile defers M15 explicitly. Validate the enabled and deferred consumer
configuration against the catalog before starting a worker. Preserve each
event's release-profile obligation across retries and deployment changes.
An enabled mandatory consumer that is missing or fails must prevent
completion. A deferred consumer receives no fabricated receipt. Preserve
the event and its history for future M15 integration without duplicating any
already recorded effects.

Before M16 acceptance, test MVP and full-profile completion, invalid
configuration, a missing enabled handler, bounded retries and duplicate
delivery. Verify migration compatibility with existing events and receipts
and a future upgrade to the full profile. Keep existing event names and
payloads. Runtime implementation belongs to the M16 milestone.
