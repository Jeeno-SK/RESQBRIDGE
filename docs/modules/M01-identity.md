# M01 — Identity and Access Management

**Approved under the architecture baseline and the D04 M01 amendment.**

## 1. Module identifier and name

M01 — Identity and Access Management

## 2. Purpose and objectives

Bind access to active identities and scoped memberships.

## 3. Problem addressed

A valid login alone says nothing about object access.

## 4. Functional responsibilities

**Service boundary.** Access decisions only. M02 retains audit events.

- User authentication and logout.
- Secure session management.
- Organization and membership management.
- Role-based and object-level authorization.
- Account activation and deactivation.
- CSRF protection.
- Authentication expiry handling.

## 5. Explicit exclusions

Do not assign unrestricted access merely because a user is authenticated.

The [permission matrix](../security/permission-matrix.json) defines operation-level authorization.

## 6. Actors and authorized users

Anonymous witness, registered reporter, simulated dispatcher, simulated responder, hospital coordinator, verified adult volunteer, organization administrator, authorized auditor and simulation operator. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M01-001** — User authentication and logout. Only the valid login creates access and logout removes it.
- **FR-M01-002** — Secure session management. The read exposes no protected data.
- **FR-M01-003** — Organization and membership management. Only active memberships grant scoped visibility.
- **FR-M01-004** — Role-based and object-level authorization. Access is denied with no mutation.
- **FR-M01-005** — Account activation and deactivation. The inactive identity cannot perform it.
- **FR-M01-006** — CSRF protection. The server rejects it before persistence.
- **FR-M01-007** — Authentication expiry handling. The client requests renewed access without reporting success.

## 8. Mandatory implementation prerequisites

M00.

## 9. Optional runtime integrations

M02 may consume access outcomes later.

## 10. Backend components and proposed files

Under `backend/apps/identity/` use `__init__.py`, `apps.py`, `services.py` (authenticate_session), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/identity/` propose `components/Session.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Provide `pages/` for the full workflow.

## 12. Database entity ownership

users, organizations, memberships. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — users, organizations, memberships. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Sign in and out, inspect session, manage organizations, memberships and account status. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `authenticate_session`, `check_access`, `change_membership`.

Event boundary — MembershipChanged, AccountDeactivated. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Authenticate → resolve active membership → check object scope → allow or deny. Logout or expiry ends access.

## 16. Input validation and error handling

Reject inactive accounts, invalid CSRF and inconsistent memberships. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Valid authentication succeeds.
- Invalid authentication fails safely.
- Unauthorized requests are rejected.
- Cross-organization data access is denied.
- Session expiry is handled correctly.

## 18. Failure handling and recovery behavior

Clear expired access and require fresh authentication before another protected operation.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). See the [acceptance evidence](../deployment/M01_ACCEPTANCE.md).

- **TC-M01-001** (FR-M01-001) — Sign in with valid and invalid fixtures then log out. **AC-M01-001** — Only the valid login creates access and logout removes it.
- **TC-M01-002** (FR-M01-002) — Expire a session before a protected read. **AC-M01-002** — The read exposes no protected data.
- **TC-M01-003** (FR-M01-003) — Move between two synthetic organization contexts. **AC-M01-003** — Only active memberships grant scoped visibility.
- **TC-M01-004** (FR-M01-004) — Request another organization’s object with a valid session. **AC-M01-004** — Access is denied with no mutation.
- **TC-M01-005** (FR-M01-005) — Deactivate an active account then try a protected operation. **AC-M01-005** — The inactive identity cannot perform it.
- **TC-M01-006** (FR-M01-006) — Submit a session write without valid CSRF proof. **AC-M01-006** — The server rejects it before persistence.
- **TC-M01-007** (FR-M01-007) — Expire a session during a form submission. **AC-M01-007** — The client requests renewed access without reporting success.

## 20. Completion checklist

- [x] Approve the service boundary and relevant D04 and D06 decisions.
- [x] Verify prerequisites, owner access and the session workflow against the approved contracts.
- [x] Run mapped acceptance and regression checks and record the evidence.

Baseline [REST operations](../api/OPERATIONS.md) API-003, API-004, API-005, API-006, API-007, API-008, API-009, API-010, API-011, API-012 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).


## Approved M01 amendment

Apply the [D04 M01 amendment](../security/DECISIONS.md#d04-m01-amendment).
Enforce both approved session limits on the server. Require an explicit platform
administrator grant for organization creation and atomically provision the
organization and initial administrator membership. Other access remains scoped.
API-008's current organization-admin rule is superseded by this amendment.

An authorized operator provisions a first pending membership after verifying
the association. API-010 accepts accounts already associated with its organization.
M01 owns protected provisioning provenance and M02 retains centralized audit.
See the [operator runbook](../deployment/M01_RUNBOOK.md).
