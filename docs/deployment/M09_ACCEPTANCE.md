# M09 acceptance record

Scope is the owner-approved synthetic `m09` development profile on the
accepted `develop` revision `93189c7`. M09 owns victim aliases and
observations. The dispatcher incident and responder assignment panels
compose victim details and a paginated history for handover preparation.

| Case | Coverage |
| --- | --- |
| TC-M09-001 | Register two different aliases and list both for the incident. |
| TC-M09-002 | Attach an observation to the second victim and confirm the first history is empty. |
| TC-M09-003 | Append a second observation and reload the ordered history. |
| TC-M09-004 | Submit the wrong expected incident for a victim and verify rejection with no write. |
| TC-M09-005 | Compare the authorized preparation summaries for both victims. |
| TC-M09-006 | Deny cross-tenant access, unassigned responders, reserved assignments and completed assignments. |
| API-TC-038 to API-TC-041 and API-TC-092 | Verify scoped response shapes, authorization, pagination, validation, CSRF and rollback on audit failure. |
| DB-TC-020 and DB-TC-021 | Verify PostgreSQL constraints, tenant consistency, concurrent alias uniqueness, and immutable evidence privileges. |

Run the M09 API tests through pytest and `python -m tests.postgres_victim_acceptance`
inside the isolated API service with an active synthetic `m09-dispatcher`.
For upgrade testing, use a fresh volume with the accepted MVP and retain
an incident, its original audit entry, and outbox event as markers. Boot
`bootstrap_victim_release` in `m09` mode and verify both tables and that
the original markers survive with the same identities.

Use the [HTTPS demo instructions](../../README.md#m09-multi-victim-development-demo)
for the Chromium and Firefox workflow.

## Results

- Chromium 160.0.8195.19 and Firefox 162.0 passed the M09 HTTPS acceptance cases.
- A clean PostGIS install and the v0.1.0 upgrade passed. The upgrade retained
  the original incident, audit record, and outbox event identities. A fresh
  `mvp` instance omitted both M09 tables and returned 404 for the victim API.
- PostgreSQL rejected cross-tenant associations and concurrent duplicate
  aliases and protected both evidence tables against runtime changes.
- Production builds for `m09` and `mvp`, TypeScript, ESLint and all seven
  frontend unit tests passed.

M15 handover versions remain outside this profile. Owner acceptance and
merge remain pending.

The owner accepted this module for inclusion in the Stage 3 integration PR.
The original standalone PR record above captures its status at verification.
Stage 3 merge acceptance is a separate gate.
