# M10 acceptance record

Scope is the owner-approved `m10` profile on accepted `develop` `93189c7`.
Review and publication operate within the administrator's organization.
Public reads use the configured synthetic publisher. The demo contains
synthetic display text and the fixed English and Tamil prototype notices.

| Case | Verification |
| --- | --- |
| TC-M10-001 | Draft and approved fixture text stays private until publication. Only the current published translation appears. |
| TC-M10-002 | Switch languages independently. The reader identifies a language with no published text. |
| TC-M10-003 | Publish a replacement and confirm both approval records remain visible in admin history. Withdraw the current version and verify it is removed from the public API. |
| TC-M10-004 | Open the reader directly and inspect the prototype limitation before the articles. |
| TC-M10-005 | Inspect the English and Tamil official-services notice. The notice initiates no communication. |
| TC-M10-006 | Reload offline. Verify the cache contains the fixed notices exclusively and the page shows no draft or published article text. |
| API-TC-042–046 and API-TC-093 | Verify publication filtering, scoped authoring, review preconditions, CSRF, isolation and approval evidence. |
| DB-TC-022/023 | Check isolated bootstrap, concurrent version numbering, one publication slot per translation, and protected evidence. |

Run the backend pytest suite and `python -m tests.postgres_guidance_acceptance`
inside the isolated PostGIS runtime with a synthetic `m10-admin`. Seed an
accepted v0.1.0 database in a separate volume, mark an incident and its
audit/outbox records, then apply `bootstrap_guidance_release` with `m10`
and verify the same identities alongside successful guidance publication.

See the [HTTPS demo instructions](../../README.md#m10-guidance-development-demo).

## Results

- Chromium 160.0.8195.19 and Firefox 162.0 passed publication, replacement,
  translation and offline notice verification.
- Clean PostGIS installation and the v0.1.0 upgrade passed. The prior
  incident, audit and outbox identities were retained. PostgreSQL passed
  concurrent revision and evidence protection checks with the runtime role.
- A fresh `mvp` database omitted both M10 tables and the guidance API returned 404.
- Backend pytest passed 78 tests. Ruff lint and formatting, migration drift,
  TypeScript, both production builds, ESLint and seven frontend tests passed.

Real guidance requires approved source content and translations. Owner
acceptance and merge remain pending.

The owner accepted this module for inclusion in the Stage 3 integration PR.
The original standalone PR record above captures its status at verification.
Stage 3 merge acceptance is a separate gate.
