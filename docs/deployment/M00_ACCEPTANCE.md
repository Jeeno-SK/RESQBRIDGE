# M00 acceptance evidence

Baseline `b23b45dc741472c37b1b5751c50140337c3500bc`. Local Windows Docker Desktop engine 29.8.1 and Compose 5.5.1. The approved tag retains the architecture manifest. This report records local and hosted implementation evidence.

## Local cases

| Case | Result and observed evidence |
|---|---|
| TC-M00-001 | PASS. Two no-cache pinned builds resolved Python 3.12.16, Django 5.2.20 and Node 22.24.0 with identical dependency fingerprints and unchanged lockfiles. Two clean frontend rebuilds after the permissions fix matched. Final frontend bundle SHA-256 was `9cf312c754d1a4b8f23b913e5d9e848c5a50eb6ffd3c3c666b6a75e11066e0ac`. |
| TC-M00-002 | PASS. API readiness was rendered by the typed React shell. Chromium 160.0.8195.19 and Firefox 162.0 passed live readiness, keyboard navigation and English/Tamil switching with zero uncaught page errors. |
| TC-M00-003 | PASS. Development, test, demonstration and simulation projects each reached readiness with a distinct database identity. |
| TC-M00-004 | PASS. PostgreSQL 17.5 and PostGIS 3.5.2. The SRID 4326 proximity fixture passed and the test migration role rejected raw longitude 181 using an isolated fixture constraint. The fixture does not implement the future location module. |
| TC-M00-005 | PASS. A wrong database name and real-adapter configuration independently prevented startup. The valid targets reached readiness. |
| TC-M00-006 | PASS. Ruff lint and format, migration drift, pytest, TypeScript build, ESLint and Vitest passed locally and in hosted CI on the clean tree. Hosted Ruff rejected the isolated unused import. CI passed again after removal. |
| TC-M00-007 | PASS. A test-only client request exceeded Django's query field limit and returned a structured 400. The same UUID appeared in the body, response header and application log. The proof marker was absent from the log. The structured 404 regression also passed. |
| TC-M00-008 | PASS. After the write transaction committed, a fresh PostgreSQL connection read the committed outbox event and confirmed that the rolled-back event was absent. The fixture cleaned up its committed row. Reusing a consumer receipt prevented a duplicate effect. Unit tests also verified denial of unauthorized consumers, effect rollback and controlled replay. |
| TC-M00-009 | PASS. Real delivery is refused before startup. The backend uses an internal network and could not reach the controlled cross-environment sentinel. No live emergency service was contacted during testing. |
| TC-M00-010 | PASS. Stopping the test database left liveness at 200 and readiness at 503. Restart restored readiness. |

## D09 and runtime D10 evidence

- Clean migration and rerun completed. The pending-migration check passed. No default `auth_user` table exists. The runtime role cannot insert into migration history or update consumer receipts. M01 migrations remain excluded.
- A synthetic PostgreSQL snapshot restored one fixture row with matching checksum `1b8736f5cae0a3587e2b0bf8c2c91e5e`. Source cleanup and all four environment sentinels matched their original values.
- A deliberately unsafe test API release exited. Recreating the previous API image restored readiness, preserved its image ID and left all four environment sentinels unchanged.
- Final local totals were **18 backend tests, 3 frontend unit tests, 2 browser checks**, the isolated PostgreSQL acceptance program and the four-environment runtime check. All passed.

## Hosted GitHub Actions evidence for TC-M00-006

The `M00 checks` workflow ran on `m00/ci-verification`. The initial clean and restored commits both use tree `af153c8dd5cd3242b5da9c7cce30e52193d480dc`.

| Case | Commit SHA | Workflow | Result |
|---|---|---|---|
| Initial clean tree | `3e5eb6d0021da2a30b6a3d72a126de07f7a19976` | [Run 49840107484](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/49840107484) | PASS |
| Isolated unused import | `f37459c71d43ba103d0fa8c19785ff7cdfb07cd4` | [Run 49840330880](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/49840330880) | EXPECTED FAIL. Ruff reported `F401` in `backend/m00_ci_lint_sentinel.py` and exited 1. The frontend job passed. |
| Restored clean tree | `7f3f16d8c0dd72e826ff58b345335a21c2a1811a` | [Run 49840526030](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/49840526030) | PASS. The tree SHA matches the initial clean tree. |

All ten M00 acceptance cases have passing evidence. The deliberate failure satisfies the negative assertion in AC-M00-006.

## Integration regression

The final M00 regression run passed Ruff lint and formatting, Django migration drift, 19 backend tests, the frontend build and lint, 3 frontend unit tests, and Chromium 160.0.8195.19 and Firefox 162.0 smoke tests. The PostgreSQL acceptance fixture passed with the fresh-connection commit and rollback assertions.

The four-environment runtime check passed for readiness, distinct database identities, fail-closed settings, cross-environment isolation, dependency failure and recovery, snapshot restore, and API rollback. The restored fixture matched one row and checksum `d845b2b5af8e8b12372ed57a5ce40e9f`. All four environment sentinels remained unchanged after restore and rollback.

## Reproduce

See the [runbook](M00_RUNBOOK.md). Commands used included `docker compose build --no-cache api web`, `docker compose build --no-cache web`, `docker compose up -d --no-build --wait`, `docker compose run --rm --no-deps acceptance`, `python -B scripts/m00_runtime_checks.py`, `python manage.py makemigrations --check --dry-run --settings=config.test_settings`, Ruff lint and format checks, `python -m pytest -q`, and frontend `npm run build`, `npm run lint`, `npm test` and `npm run e2e`. Run Compose commands with the isolated environment and test override specified in the runbook.

The first browser attempt exposed a non-root Vite cache permission error. The next check exposed a Docker Desktop ingress problem on the internal-only bridge. The corrections give the frontend a writable Vite temp directory and a loopback ingress bridge while the backend and database remain internal. No domain module, real emergency adapter or M01 migration was added.
