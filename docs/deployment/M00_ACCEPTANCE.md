# M00 acceptance evidence

Baseline `b23b45dc741472c37b1b5751c50140337c3500bc`. Local Windows Docker Desktop engine 29.8.1 and Compose 5.5.1. The approved tag retains the architecture manifest. This report records implementation evidence in the uncommitted worktree.

## Local cases

| Case | Result and observed evidence |
|---|---|
| TC-M00-001 | PASS. Two no-cache pinned builds resolved Python 3.12.16, Django 5.2.20 and Node 22.24.0 with identical dependency fingerprints and unchanged lockfiles. Two clean frontend rebuilds after the permissions fix matched. Final frontend bundle SHA-256 was `9cf312c754d1a4b8f23b913e5d9e848c5a50eb6ffd3c3c666b6a75e11066e0ac`. |
| TC-M00-002 | PASS. API readiness was rendered by the typed React shell. Chromium 160.0.8195.19 and Firefox 162.0 passed live readiness, keyboard navigation and English/Tamil switching with zero uncaught page errors. |
| TC-M00-003 | PASS. Development, test, demonstration and simulation projects each reached readiness with a distinct database identity. |
| TC-M00-004 | PASS. PostgreSQL 17.5 and PostGIS 3.5.2. The SRID 4326 proximity fixture passed and the test migration role rejected raw longitude 181 using an isolated fixture constraint. The fixture does not implement the future location module. |
| TC-M00-005 | PASS. A wrong database name and real-adapter configuration independently prevented startup. The valid targets reached readiness. |
| TC-M00-006 | LOCAL PASS. Ruff lint and format, migration drift, pytest, TypeScript build, ESLint and Vitest passed. A deliberate unused import made Ruff return 1. Hosted GitHub Actions execution is NOT EXECUTED because this task did not commit or push the workflow. |
| TC-M00-007 | PASS. A structured 404 had the same UUID in its body, response header and redacted log. The proof marker in the query did not appear in the captured log. |
| TC-M00-008 | PASS. A PostgreSQL write survives commit and the aborted outbox write disappears. Reusing a consumer receipt prevents a duplicate effect. Unit tests also verify denial of unauthorized consumers, effect rollback and controlled replay. |
| TC-M00-009 | PASS. Real delivery is refused before startup. The backend uses an internal network and could not reach the controlled cross-environment sentinel. No live emergency service was contacted during testing. |
| TC-M00-010 | PASS. Stopping the test database left liveness at 200 and readiness at 503. Restart restored readiness. |

## D09 and runtime D10 evidence

- Clean migration and rerun completed. The pending-migration check passed. No default `auth_user` table exists. The runtime role cannot insert into migration history or update consumer receipts. M01 migrations remain excluded.
- A synthetic PostgreSQL snapshot restored one fixture row with matching checksum `1b8736f5cae0a3587e2b0bf8c2c91e5e`. Source cleanup and all four environment sentinels matched their original values.
- A deliberately unsafe test API release exited. Recreating the previous API image restored readiness, preserved its image ID and left all four environment sentinels unchanged.
- Final local totals were **18 backend tests, 3 frontend unit tests, 2 browser checks**, the isolated PostgreSQL acceptance program and the four-environment runtime check. All passed. These runs provide local evidence. Hosted CI remains pending.

## Reproduce

See the [runbook](M00_RUNBOOK.md). Commands used included `docker compose build --no-cache api web`, `docker compose build --no-cache web`, `docker compose up -d --no-build --wait`, `docker compose run --rm --no-deps acceptance`, `python -B scripts/m00_runtime_checks.py`, `python manage.py makemigrations --check --dry-run --settings=config.test_settings`, Ruff lint and format checks, `python -m pytest -q`, and frontend `npm run build`, `npm run lint`, `npm test` and `npm run e2e`. Run Compose commands with the isolated environment and test override specified in the runbook.

The first browser attempt exposed a non-root Vite cache permission error. The next check exposed a Docker Desktop ingress problem on the internal-only bridge. The corrections give the frontend a writable Vite temp directory and a loopback ingress bridge while the backend and database remain internal. No domain module, real emergency adapter or M01 migration was added.
