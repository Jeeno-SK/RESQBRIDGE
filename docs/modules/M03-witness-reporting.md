# M03 — Smart Witness Reporting

**Approved baseline and D04 M03 amendment.**

## 1. Module identifier and name

M03 — Smart Witness Reporting

## 2. Purpose and objectives

Accept accessible bilingual witness reports and issue protected receipts.

## 3. Problem addressed

Retries and corrections can duplicate or overwrite witness evidence.

## 4. Functional responsibilities

**Service boundary.** M07 links, M04 resolves locations and M08 reviews hazards.

- Accessible accident report form.
- English and Tamil reporting interfaces.
- Report description and estimated victim count.
- Capture of reported location and uncertainty.
- Capture of witness-reported hazard observations.
- Unique client report identifier.
- Server receipt generation.
- Optional synthetic attachments.
- Report correction through addenda.
- Protected anonymous receipt access.

## 5. Explicit exclusions

Do not perform incident reconciliation, medical diagnosis or resource dispatch.

## 6. Actors and authorized users

Anonymous witnesses and registered reporters. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M03-001** — Accessible accident report form. One report is accepted and its receipt is reachable.
- **FR-M03-002** — English and Tamil reporting interfaces. Labels change and entered values remain intact.
- **FR-M03-003** — Report description and estimated victim count. The first response contains a structured error and only the correction persists.
- **FR-M03-004** — Capture of reported location and uncertainty. The reported uncertainty survives retrieval.
- **FR-M03-005** — Capture of witness-reported hazard observations. The original wording remains attributed to the witness.
- **FR-M03-006** — Unique client report identifier. Exactly one original report exists.
- **FR-M03-007** — Server receipt generation. Only the response shows server receipt and neither view claims dispatch.
- **FR-M03-008** — Optional synthetic attachments. Only the attached report references that artifact.
- **FR-M03-009** — Report correction through addenda. The original is unchanged and one linked addendum appears.
- **FR-M03-010** — Protected anonymous receipt access. Only the authorized request reveals the receipt.

## 8. Mandatory implementation prerequisites

M00, M02.

## 9. Optional runtime integrations

M04 normalization, M05 queueing and M06 assistance later. AI remains optional.

## 10. Backend components and proposed files

Under `backend/apps/witness_reporting/` use `__init__.py`, `apps.py`, `services.py` (submit_report), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/witness-reporting/` propose `components/ReportForm.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Provide `pages/` for the full workflow.

## 12. Database entity ownership

reports, report_addenda, attachments. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — reports, report_addenda, attachments, report_receipts. The last table is an [owner-approved addition](../database/SCHEMA_CHANGE_REGISTER.md). Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Submit report, retrieve protected receipt, append correction, attach synthetic artifact. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `submit_report`, `append_addendum`, `select_receipt`.

Event boundary — ReportReceived, AddendumRecorded. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Enter observations → assign client UUID → validate → commit original → issue receipt. Corrections append only.

## 16. Input validation and error handling

Reject malformed identifiers, negative estimates and invalid attachments. Require receipt proof. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Valid reports are accepted.
- Invalid inputs produce structured errors.
- Original reports remain unchanged when corrections are submitted.
- Repeated submissions do not create duplicate reports.
- Receipt status never implies responder dispatch.
- Reporting works without AI.

## 18. Failure handling and recovery behavior

Retry with the same UUID. Enforce original uniqueness within M03 before M05 exists. Never infer dispatch from receipt.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md) and record
results in the [M03 acceptance evidence](../deployment/M03_ACCEPTANCE.md).

- **TC-M03-001** (FR-M03-001) — Complete a valid form using only the keyboard with AI disabled. **AC-M03-001** — One report is accepted and its receipt is reachable.
- **TC-M03-002** (FR-M03-002) — Switch a populated form between English and Tamil. **AC-M03-002** — Labels change and entered values remain intact.
- **TC-M03-003** (FR-M03-003) — Submit a negative victim estimate then correct it. **AC-M03-003** — The first response contains a structured error and only the correction persists.
- **TC-M03-004** (FR-M03-004) — Submit an uncertain location. **AC-M03-004** — The reported uncertainty survives retrieval.
- **TC-M03-005** (FR-M03-005) — Submit a reported hazard. **AC-M03-005** — The original wording remains attributed to the witness.
- **TC-M03-006** (FR-M03-006) — Replay a submission concurrently with the same client UUID. **AC-M03-006** — Exactly one original report exists.
- **TC-M03-007** (FR-M03-007) — Compare local save and successful server response. **AC-M03-007** — Only the response shows server receipt and neither view claims dispatch.
- **TC-M03-008** (FR-M03-008) — Submit with and without a permitted synthetic attachment. **AC-M03-008** — Only the attached report references that artifact.
- **TC-M03-009** (FR-M03-009) — Append a correction and compare original content. **AC-M03-009** — The original is unchanged and one linked addendum appears.
- **TC-M03-010** (FR-M03-010) — Read a receipt with valid proof then without proof. **AC-M03-010** — Only the authorized request reveals the receipt.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D02, D04, D05, D07.
- [ ] Verify prerequisites, owner access and ReportForm workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-015, API-016, API-017, API-018, API-019 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).

The anonymous client generates 32 random bytes using a cryptographically secure generator before submission and retains the proof for the retry window in client memory or approved protected storage outside IndexedDB. Send it only over HTTPS in X-Receipt-Proof. The server assigns the configured synthetic intake organization and stores only a scoped keyed SHA-256 verifier. Never echo proof or expose it in URLs, telemetry or logs. Retry with the same UUID, canonical payload and original proof. With valid unrevoked proof, return the existing receipt after a lost response. Changed content conflicts. Missing or invalid proof reveals no report state. Rotation requires valid existing proof and a new independently generated client proof in X-New-Receipt-Proof. Serialize rotation and reject reuse. If both proof and response are lost, fail closed. Separate recovery without proof requires owner approval.
