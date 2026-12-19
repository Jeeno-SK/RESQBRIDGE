# M08 acceptance record

M08 targets the owner-approved `m08` development profile on accepted
`develop` `93189c7`. It uses isolated synthetic datasets. It renders attributed
hazard observations in the dispatcher incident detail and uses manual review.

| Acceptance case | Verification |
| --- | --- |
| TC-M08-001 | Record conflicting statements and list both on the authorized incident. |
| TC-M08-002 | Review an observation and compare its source and original timestamp with the recorded evidence. |
| TC-M08-003 | Review one observation and confirm another remains reported, then mark it disputed. |
| TC-M08-004 | Append a correction and follow its predecessor reference after reload. PostgreSQL rejects a correction that references another incident. |
| TC-M08-005 | Verify dispatcher access, member and tenant denial, unauthorized mutation denial, and no cross-tenant list or filter results. |
| TC-M08-006 | Exercise manual review and correction with M06 absent. |
| API-TC-035 to API-TC-037 | Verify response shape, linked-report scope, input validation, CSRF, version preconditions, filtered pagination and rollback on audit failure. |
| DB-TC-019 | Verify concurrent review, frozen source evidence, protected relationships, runtime privileges and a clean migration. |

Run `backend/tests/test_hazard_intelligence.py` with the backend pytest suite.
Run `python -m tests.postgres_hazard_acceptance` inside the isolated synthetic
M08 API container with an active synthetic dispatcher named `m08-dispatcher`.
For an upgrade, bootstrap the accepted MVP in a separate PostgreSQL volume
and create a synthetic incident. Run `bootstrap_hazard_release` in `m08`
mode, add a hazard, and compare the original incident, audit and outbox
records. Use the [HTTPS demo instructions](../../README.md#m08-scene-hazard-development-demo)
for the Chromium and Firefox smoke suite.

## Results

- Chromium 160.0.8195.19 and Firefox 162.0 passed the M08 HTTPS cases.
- Clean PostGIS bootstrap, concurrent review, evidence immutability and role
  privileges passed. The v0.1.0 upgrade retained the synthetic incident,
  audit history and outbox identity. A fresh `mvp` instance returned 404 for
  the hazard API and omitted the M08 table.
- Backend pytest passed all 78 tests. Ruff lint and format, Django migration
  drift, TypeScript, ESLint, all seven frontend tests and both profile
  production builds passed.

Owner acceptance and merge remain pending.

The owner accepted this module for inclusion in the Stage 3 integration PR.
The original standalone PR record above captures its status at verification.
Stage 3 merge acceptance is a separate gate.
