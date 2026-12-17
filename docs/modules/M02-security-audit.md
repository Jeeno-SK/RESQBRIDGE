# M02 — Emergency Cybersecurity and Auditing

**Approved baseline and D04 M02 amendment.**

## 1. Module identifier and name

M02 — Emergency Cybersecurity and Auditing

## 2. Purpose and objectives

Make security and business actions attributable while minimizing recorded data.

## 3. Problem addressed

Uncorrelated logs obscure denials and may reveal sensitive values.

## 4. Functional responsibilities

**Service boundary.** M01 determines identity and membership.

- Security event recording.
- Business audit event recording.
- Request correlation.
- Input protection and security middleware.
- Rate-limiting policy.
- Sensitive information redaction.
- Authorized audit queries.
- Security configuration validation.

## 5. Explicit exclusions

Do not implement offensive security functionality or surveillance capabilities.

## 6. Actors and authorized users

Authorized auditors and security operators. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M02-001** — Security event recording. A security event records the denial without sensitive input.
- **FR-M02-002** — Business audit event recording. The original audit event remains unchanged.
- **FR-M02-003** — Request correlation. Both views reference the same request identifier.
- **FR-M02-004** — Input protection and security middleware. Middleware or server validation rejects it without relying on the form.
- **FR-M02-005** — Rate-limiting policy. Excess requests receive the policy response.
- **FR-M02-006** — Sensitive information redaction. No marker appears in captured logs.
- **FR-M02-007** — Authorized audit queries. Only the scoped auditor receives matching rows.
- **FR-M02-008** — Security configuration validation. Configuration validation reports the invalid policy before use.

## 8. Mandatory implementation prerequisites

M00, M01.

## 9. Optional runtime integrations

Later domains may supply business events.

## 10. Backend components and proposed files

Under `backend/apps/security_audit/` use `__init__.py`, `apps.py`, `services.py` (record_security_event), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`. Add `middleware.py` for request protection.

## 11. Frontend components and proposed files

Under `frontend/src/features/security-audit/` propose `components/AuditHistory.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Keep the reader view scoped to returned data. Embed the component without a dedicated route.

## 12. Database entity ownership

audit_events, security_events. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — audit_events, security_events. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Query scoped audit and security history. Recording is internal. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `record_security_event`, `record_audit`, `select_history`.

Event boundary — Consumes authorized domain audit signals. No public event feed. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Validate request → correlate → redact → append → expose scoped query.

## 16. Input validation and error handling

Reject invalid policy inputs and unscoped queries. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Unauthorized actions are recorded appropriately.
- Sensitive values are excluded from logs.
- Ordinary users cannot modify audit records.
- Security controls do not depend solely on frontend validation.

## 18. Failure handling and recovery behavior

Apply the [D04 M02 amendment](../security/DECISIONS.md#d04-m02-amendment) for
transaction rollback and denial evidence failures.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). See the [M02 acceptance report](../deployment/M02_ACCEPTANCE.md).

- **TC-M02-001** (FR-M02-001) — Attempt an unauthorized change. **AC-M02-001** — A security event records the denial without sensitive input.
- **TC-M02-002** (FR-M02-002) — Record an approved business action then try an ordinary-user edit. **AC-M02-002** — The original audit event remains unchanged.
- **TC-M02-003** (FR-M02-003) — Trace an action across request and audit views. **AC-M02-003** — Both views reference the same request identifier.
- **TC-M02-004** (FR-M02-004) — Send invalid input directly to the server. **AC-M02-004** — Middleware or server validation rejects it without relying on the form.
- **TC-M02-005** (FR-M02-005) — Exceed the configured synthetic request allowance. **AC-M02-005** — Excess requests receive the policy response.
- **TC-M02-006** (FR-M02-006) — Insert synthetic sensitive markers in a rejected form. **AC-M02-006** — No marker appears in captured logs.
- **TC-M02-007** (FR-M02-007) — Query audit history as an auditor and an ordinary user. **AC-M02-007** — Only the scoped auditor receives matching rows.
- **TC-M02-008** (FR-M02-008) — Load an invalid security policy fixture. **AC-M02-008** — Configuration validation reports the invalid policy before use.

## 20. Completion checklist

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D04, D06.
- [ ] Verify prerequisites, owner access and AuditHistory workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-013, API-014 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
