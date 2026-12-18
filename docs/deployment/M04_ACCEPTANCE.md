# M04 acceptance evidence

**Local acceptance passed.** Hosted verification is tracked on the M04 pull request.

M04 starts from accepted M03 revision `743d8bd`. The
[approved amendment](../security/DECISIONS.md#approved-m04-api-amendment)
defines the scoped projection and centimetre precision.

| Gate | Evidence |
| --- | --- |
| TC-M04-001 and API-020/022 | Backend checks reject invalid longitude and latitude, nonfinite values, excess decimal places, overflow and accuracy without a point. Exact JSON decimals preserve the database limit and reject values just above it. |
| TC-M04-002–005 | The HTTPS workflow captures device coordinates and accuracy, exercises permission denial with manual and incomplete reports, and retains the source and uncertainty on normalization. Identical concurrent normalization produces one observation for the same actor and evidence. |
| TC-M04-006/007 and API-021/022 | Dispatcher review appends revisions while retaining M03 evidence. Browser reload restores the three location layers, including null locations. Tests verify same-organization and active-role scope, CSRF, rollback on audit failure, redacted audit and outbox records, and resolution selector provenance. |
| DB-TC-010/011 | PostGIS clean installation and M03 upgrade passed. Both runs checked repeat migrations, geography and GiST indexes, database rejection cases, runtime immutability, preserved M03 evidence and eight concurrent ordered revisions. |
| Local suites | 65 backend tests and six frontend tests passed. Ruff, Django migration drift on SQLite and PostgreSQL, the frontend build and ESLint passed. Two HTTPS runs each passed in Chromium 160.0.8195.19 and Firefox 162.0. |
| M00–M03 regressions | M00 four-environment readiness, isolation, failure/recovery, restore and rollback passed. PostgreSQL spatial/outbox checks, M01 identity and M02 audit fixtures, M01–M03 migration checks, and M00–M03 browser regressions passed. Earlier-phase migration checks now choose their own graph targets with M04 installed. |

Apply M04 through `manage.py bootstrap_m04`. In separate disposable PostGIS
projects, run `python -m tests.postgres_location_acceptance clean` and
`python -m tests.postgres_location_acceptance upgrade` with the migration
role. For the browser workflow, run `frontend/scripts/location-live-smoke.mjs`
against isolated HTTPS loopback with one synthetic intake organization and
an active dispatcher in that organization. Set `RESQ_BROWSER_URL`,
`RESQ_M04_REVIEWER` and `RESQ_M04_PASSWORD` in the test shell.

Device accuracy rounds up to whole metres at M03 intake under its existing
contract. M04 preserves that recorded uncertainty and accepts centimetre
precision for its own observations and resolutions. The review map plots
coordinates without a third-party basemap. The browser retains the observation
reference for reload and fetches its protected contents again after authorization.
