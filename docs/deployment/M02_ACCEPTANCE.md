# M02 acceptance evidence

M02 implements centralized append-only evidence, organization-scoped history
and request protection under the D04 amendment and SC-14. The feature starts
from accepted M01 commit `da91a0d`. All fixtures are synthetic.

| Case | Observed verification |
|---|---|
| TC-M02-001 | Unauthorized scoped membership write returned 404 and recorded a correlated redacted security event. Injected evidence failure preserved a 401 and emitted only a request-ID alert. |
| TC-M02-002 | The mandatory audit row shared the business transaction. Injected audit persistence failure returned 503 and rolled back the organization, membership and outbox writes. Replay preserved the original row. Ordinary HTTP writes returned 405. |
| TC-M02-003 | API-013/API-014 displayed the original HTTP request ID for the successful mutation and scoped denial. The live Chromium and Firefox workflows verified the same identifiers. |
| TC-M02-004 | A direct oversized request returned structured 413. Invalid input was rejected without relying on a browser form. |
| TC-M02-005 | Live login requests exceeded the configured source budget and returned 429 with Retry-After. PostgreSQL admitted five of twelve concurrent requests in each isolated organization. Expiry and untrusted forwarding tests passed. Stopping the disposable database produced a fail-closed 503 while liveness stayed 200. Restart restored request handling. |
| TC-M02-006 | The synthetic private input was absent from captured request logs and the scoped history response. Evidence metadata was empty. |
| TC-M02-007 | Both APIs returned scoped items for an active auditor, denied ordinary users and refused a cursor reused under a different scope. Global evidence remained outside tenant queries. |
| TC-M02-008 | Invalid budget, window and proxy settings were rejected. Compose startup rejected an invalid window and a wildcard allowed-host setting. The valid configuration reached readiness. |

## Database and regression evidence

- All 47 backend pytest cases passed, including 31 M00/M01 cases. Ruff
  lint and formatting and Django migration drift passed. The frontend production
  build, ESLint and all five Vitest cases passed.

- PostgreSQL clean installation and M01 upgrade passed in separate databases.
  Bootstrap reruns had no pending migrations. The upgrade retained the M01 account,
  organization and membership and the M00 outbox fixture. PostgreSQL rejected invalid E05/E06 evidence and confirmed that
  the runtime role could insert and read but could not update, delete or truncate
  evidence. The protected history, scopes and API response checks cover
  API-TC-013/014 and DB-TC-005/006/060.
- M00 PostgreSQL/PostGIS checks passed coordinate validation, durable outbox
  commit, rollback and replay. M01 PostgreSQL checks passed operator
  provenance, privileges, rollback and concurrent last-administrator protection.
- The live M00 and M01 browser regressions and M02 history checks passed in
  Chromium 160.0.8195.19 and Firefox 162.0. The M01 intercepted expiry workflow
  passed in both engines.
- The final four-environment M00 suite passed readiness, distinct database
  identities, unsafe-configuration and cross-environment isolation checks,
  dependency failure and recovery, snapshot restore, and release rollback.
  The restored synthetic fixture matched one row and checksum
  `9af4bc6e04d8c9e960c60eeb7f44c90f`. Source cleanup and environment sentinels matched.
- The staged code review checked module boundaries, failure behavior, tenant
  authorization, immutable evidence, field minimization and credential patterns.
  Dependencies, lockfiles and the M01 event catalog are unchanged.

## Commands

Run Django migration drift, Ruff, and `python -m pytest -q -p no:cacheprovider`
from `backend`. Build pinned images using `docker compose build api web`.
Use `python -m tests.postgres_security_acceptance clean` and `upgrade` as
documented in the [runbook](M02_RUNBOOK.md). Run `tests.postgres_identity_acceptance`
and `tests.postgres_acceptance` against the migrated fixture database.
Run `npm run lint`, `npm test`, `npm run e2e`,
`node scripts/identity-live-smoke.mjs`, `node scripts/identity-smoke.mjs` and
`node scripts/security-audit-live-smoke.mjs` from `frontend`. Use the existing
`scripts/m00_runtime_checks.py` for four-environment regressions.

The stock Compose proxy uses its observed peer budget unless ingress trust is
explicitly configured. Production evidence retention and lifecycle changes
remain outside the synthetic prototype acceptance.

## Hosted integration

Implementation commit `a9c9ae2ecde4627ae452100ecae64f6ed41d8118` passed the
[feature push](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/50023322036)
and [PR checks](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/50023390762).
[PR #3](https://github.com/Jeeno-SK/RESQBRIDGE/pull/3) merged the reviewed tree
into develop at `4f114d08f1653c505f4d85ef165feb5c53fd64a9`.
The [post-merge backend and frontend CI](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/50023701763)
passed on that exact revision. Git verified the merged tree matched the
reviewed feature tree. Hosted CI emitted inherited GitHub Action runtime
deprecation warnings and both jobs succeeded.

## Change inventory

### Modified

- `backend/apps/identity/management/commands/bootstrap_m01.py`
- `backend/apps/identity/management/commands/provision_identity.py`
- `backend/apps/identity/services.py`
- `backend/apps/identity/sessions.py`
- `backend/apps/identity/urls.py`
- `backend/apps/identity/views.py`
- `backend/config/base.py`
- `backend/config/settings.py`
- `backend/config/urls.py`
- `backend/tests/identity_migration_checks.py`
- `backend/tests/postgres_identity_acceptance.py`
- `compose.yaml`
- `contracts/openapi.yaml`
- `docs/API_CONTRACTS.md`
- `docs/ARCHITECTURE_BASELINE.md`
- `docs/DEVELOPMENT_STATUS.md`
- `docs/TRACEABILITY_MATRIX.md`
- `docs/api/API_TESTS.md`
- `docs/api/INTEGRATION.md`
- `docs/database/SCHEMA_CHANGE_REGISTER.md`
- `docs/database/schema-catalog.json`
- `docs/modules/M02-security-audit.md`
- `docs/security/CONTROLS.md`
- `docs/security/DECISIONS.md`
- `docs/security/PERMISSIONS.md`
- `docs/security/permission-matrix.json`
- `frontend/scripts/generate-identity.mjs`
- `frontend/src/features/identity/Session.tsx`
- `frontend/src/features/identity/contract.generated.ts`
- `frontend/vite.config.ts`

### Created

- `backend/apps/security_audit/__init__.py`
- `backend/apps/security_audit/apps.py`
- `backend/apps/security_audit/management/__init__.py`
- `backend/apps/security_audit/management/commands/__init__.py`
- `backend/apps/security_audit/management/commands/bootstrap_m02.py`
- `backend/apps/security_audit/management/commands/prune_rate_counters.py`
- `backend/apps/security_audit/middleware.py`
- `backend/apps/security_audit/migrations/0001_initial.py`
- `backend/apps/security_audit/migrations/0002_evidence_protection.py`
- `backend/apps/security_audit/migrations/__init__.py`
- `backend/apps/security_audit/models.py`
- `backend/apps/security_audit/policy.py`
- `backend/apps/security_audit/rates.py`
- `backend/apps/security_audit/services.py`
- `backend/apps/security_audit/urls.py`
- `backend/apps/security_audit/views.py`
- `backend/common/audit.py`
- `backend/tests/postgres_security_acceptance.py`
- `backend/tests/test_security_audit.py`
- `docs/deployment/M02_ACCEPTANCE.md`
- `docs/deployment/M02_RUNBOOK.md`
- `frontend/scripts/security-audit-live-smoke.mjs`
- `frontend/src/features/security-audit/AuditHistory.tsx`
