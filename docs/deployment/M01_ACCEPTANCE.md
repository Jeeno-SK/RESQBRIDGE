# M01 acceptance evidence

Local M01 acceptance passed on 2026-12-17.
Tests use synthetic identities and the M00 deployment isolation rules.

| Case | Verification |
|---|---|
| TC-M01-001 | Backend fixture covers invalid login, secure cookie, logout and old-key rejection. |
| TC-M01-002 | Backend fixture covers idle and absolute expiry and denial of protected reads. |
| TC-M01-003 | Backend fixture covers two organization scopes, paginated reads and atomic initialization with an injected outbox failure. |
| TC-M01-004 | Backend fixture covers cross-organization denial, pending scoped grants and self-elevation denial. PostgreSQL operator provenance and role checks passed. |
| TC-M01-005 | Backend fixture covers shared accounts, last-administrator denial and stale-session rejection after reactivation. PostgreSQL concurrency verification passed. |
| TC-M01-006 | Backend fixture covers CSRF rejection prior to persistence, including login and logout. |
| TC-M01-007 | Frontend unit and browser fixtures cover expiry during a write and no automatic replay. |

Run `python -m pytest -q` and Ruff from `backend`. Run the frontend build,
lint, unit tests, M00 browser smoke test and `node scripts/identity-smoke.mjs`
from `frontend`. Use the [runbook](M01_RUNBOOK.md) for PostgreSQL setup.

## Executed locally

- All 31 backend pytest cases passed, including 19 M00 regression cases. Ruff
  lint and format, Django migration drift and Git whitespace checks passed.
- SQLite clean installation, repeat migration and M00-to-M01 migration passed.
  The upgrade preserved the M00 outbox fixture and the schema uses the custom
  user table.
- Frontend production build, ESLint and five Vitest tests passed, including the
  three M00 frontend tests.
- TC-M01-007 passed on Chromium 160.0.8195.19 and Firefox 162.0 against the
  production frontend with intercepted identity API responses. The expired
  write ran once and returned to sign-in.

## PostgreSQL and live Compose

Docker Desktop 29.8.1 recovered after a forced application stop and restart.
The first Compose migration invocation selected SQLite by default. The
corrected harness selects PostgreSQL in the migration environment and verifies
the engine. The clean and M00-to-M01 upgrade suites passed in separate PostGIS
databases. Both verified migration order, repeat migration, the absence of
`auth_user` and the custom user schema. The upgrade preserved the M00 outbox
fixture. The M01 PostgreSQL suite verified runtime table privileges, operator
grant and enrollment provenance, injected enrollment rollback and concurrent
last-administrator protection.

The first live browser run exposed Vite rewriting the browser Host. The proxy
now preserves it for Django's same-origin CSRF validation. The Compose stack
passed actual CSRF bootstrap, login, organization provisioning, administrator
membership display, session restoration and logout in Chromium 160.0.8195.19 and
Firefox 162.0. The same engines passed the intercepted session-expiry workflow
and the existing live M00 keyboard, language and readiness smoke tests.

M00 PostgreSQL/PostGIS acceptance passed coordinate validation, durable outbox
commit and rollback, and replay. The final four-environment check passed
readiness, isolation, unsafe settings rejection, dependency failure and
recovery, snapshot restoration and release rollback. Its restored fixture
matched one row and checksum `4c89fca8869a53419bc7e89dbdf355d6`. Source cleanup
and all environment sentinels matched after restore and rollback.

The implementation review covered the approved module boundaries, session
expiry and version checks, tenant scoping, PostgreSQL privilege restrictions,
the provisioning transaction, generated frontend contracts and M00
compatibility. Operator evidence stays with M01 under SC-13.

## Hosted CI and integration

GitHub Actions passed the backend and frontend checks for implementation
commit `baf2a47` on both the [feature push](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/50018436397)
and the [pull request](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/50018519526).
Review and integration are tracked in [PR #2](https://github.com/Jeeno-SK/RESQBRIDGE/pull/2).

## Change inventory

Dependencies and lockfiles are unchanged.

### Modified

- `backend/config/base.py`
- `backend/config/urls.py`
- `compose.yaml`
- `contracts/openapi.yaml`
- `docs/API_CONTRACTS.md`
- `docs/ARCHITECTURE_BASELINE.md`
- `docs/DATABASE_SCHEMA.md`
- `docs/DEVELOPMENT_STATUS.md`
- `docs/TEST_PLAN.md`
- `docs/TRACEABILITY_MATRIX.md`
- `docs/api/API_TESTS.md`
- `docs/api/OPERATIONS.md`
- `docs/database/SCHEMA_CHANGE_REGISTER.md`
- `docs/database/TRANSACTIONS.md`
- `docs/modules/M01-identity.md`
- `docs/security/CONTROLS.md`
- `docs/security/DECISIONS.md`
- `docs/security/PERMISSIONS.md`
- `docs/security/permission-matrix.json`
- `frontend/package.json`
- `frontend/src/main.tsx`
- `frontend/vite.config.ts`

### Created

- `backend/apps/identity/__init__.py`
- `backend/apps/identity/apps.py`
- `backend/apps/identity/management/__init__.py`
- `backend/apps/identity/management/commands/__init__.py`
- `backend/apps/identity/management/commands/bootstrap_m01.py`
- `backend/apps/identity/management/commands/provision_identity.py`
- `backend/apps/identity/migrations/0001_initial.py`
- `backend/apps/identity/migrations/0002_protect_provenance.py`
- `backend/apps/identity/migrations/__init__.py`
- `backend/apps/identity/models.py`
- `backend/apps/identity/selectors.py`
- `backend/apps/identity/services.py`
- `backend/apps/identity/sessions.py`
- `backend/apps/identity/urls.py`
- `backend/apps/identity/views.py`
- `backend/tests/identity_migration_checks.py`
- `backend/tests/postgres_identity_acceptance.py`
- `backend/tests/test_identity.py`
- `docs/deployment/M01_ACCEPTANCE.md`
- `docs/deployment/M01_RUNBOOK.md`
- `frontend/scripts/generate-identity.mjs`
- `frontend/scripts/identity-live-smoke.mjs`
- `frontend/scripts/identity-smoke.mjs`
- `frontend/src/features/identity/Session.tsx`
- `frontend/src/features/identity/api.test.ts`
- `frontend/src/features/identity/api.ts`
- `frontend/src/features/identity/contract.generated.ts`
