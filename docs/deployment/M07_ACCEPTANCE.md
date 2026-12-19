# M07 acceptance evidence

**Local acceptance passed.** Hosted verification is tracked on the M07 pull request.

M07 starts from accepted M04 merge `8b0e1ff`. The
[approved amendment](../security/DECISIONS.md#approved-m07-reconciliation-amendment)
defines matching, the reviewer projections and the closure guard.

| Gate | Evidence |
| --- | --- |
| TC-M07-001 and 002 | Scoped incident creation and repeat creation from one reviewed anchor retain one identity. PostGIS fixtures straddled 250 metres and the time tests exercised the inclusive 30-minute limit. Missing evidence, conflict reasons and organization isolation were checked. |
| TC-M07-003–005 | The dispatcher must explicitly link a report before accepting its suggestion. Two originals remain readable, including conflicting road notes and hazards. Unlink closes just one association, and relink uses a separate historical row. |
| TC-M07-006–008 | Unauthorized and stale writes, verification without linked evidence, and closure without an assignment check are rejected. History distinguishes link and unlink and retains actor and rationale. Scoped reads and the downstream selector preserve provenance. Injected audit failure rolls back the unlink. |
| DB-TC-015–018 | PostGIS clean installation and M04 upgrade passed. Both runs checked repeat migrations, database constraints, runtime evidence permissions, position and time boundaries, eight concurrent attempts to open one incident and eight competing report links. |
| Local checks | 68 backend tests and six frontend tests passed. Ruff, ESLint, the frontend build and migration drift checks passed. Two isolated HTTPS runs each passed in Chromium 160.0.8195.19 and Firefox 162.0. |
| M00–M04 regressions | PostgreSQL spatial, identity and security suites, M01–M04 clean and upgrade migrations, M00–M04 browser regressions, and the four-environment M00 isolation, recovery, restore and rollback checks passed. The rollback check was rerun with a fixed image after the first run overlapped a rebuild. |

Run `bootstrap_m07` with the migration role. Use separate disposable PostGIS
projects for `python -m tests.postgres_incident_acceptance clean` and
`python -m tests.postgres_incident_acceptance upgrade`. Run
`frontend/scripts/incident-live-smoke.mjs` against isolated HTTPS loopback with
one synthetic intake organization and a same-organization dispatcher. Set
`RESQ_BROWSER_URL`, `RESQ_M07_REVIEWER` and `RESQ_M07_PASSWORD` locally.

Recorded thresholds and anchor resolution references are retained with each
suggestion. The accepted M03 schema has no incident-type field. Matching uses
recorded location notes, hazards and estimates, with no inferred incident type.
The current closure guard remains in force pending M13.
