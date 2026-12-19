# Stage 3 acceptance evidence

Baseline is accepted develop at 93189c7. The owner approved inclusion of M05,
M08, M09, M10 and the redesign from PRs #14 through #18. The combined profile
uses synthetic data and mock communications.

- 86 backend unit, API, permission and regression tests passed. Ruff and
  migration drift checks passed. The six-test outbox suite also passed after
  adding the Stage 3 profile to the profile-transition test.
- The Stage 3 frontend production build, ESLint and all seven unit tests passed.
  The build emitted both offline workers and the fixed bilingual fallback.
- A clean isolated PostgreSQL 17/PostGIS stack applied the MVP and all four
  add-on migrations and started the API, frontend and communications worker.
  The API and worker both reported stage3 and mock mode.
- An isolated upgrade from the accepted MVP applied all four additive
  migrations and preserved the seeded incident, audit event and outbox IDs.
- M05, M08, M09 and M10 PostgreSQL acceptance passed under the Stage 3 runtime
  role, including concurrent replay, hazard provenance, victim isolation and
  immutable guidance review history.
- All four add-on HTTPS suites passed in Chromium 160.0.8195.19 and
  Firefox 162.0. The M05 suite included offline reload, response loss, expiry
  cleanup and signed-in resumption. M08 verified correction provenance and
  access denial, M09 verified separate victim histories and assignment scope,
  and M10 verified publication, translation and offline notices.
- The combined Stage 3 scenario passed in both browsers. The same application
  and database handled witness intake, offline replay, reviewed location,
  explicit duplicate linking, hazard review, two victims with separate
  observations, synthetic guidance publication, dispatcher decisions, mock
  communication and acknowledgement, resource reservation, exact responder
  acceptance and completion, and closure blocked while an assignment was open.
- The separate MVP project built with the mvp profile. The responsive shell,
  identity, witness, location, incident reconciliation, dispatcher, mock
  communications, resource, session expiry and tenant audit browser checks
  passed in both browsers. The synthetic browser projects used a two-second
  rate-limit window to keep repeated scenarios isolated in time. The M02
  PostgreSQL suite independently verified concurrent scoped limits.

Owner acceptance of the cumulative release is pending.
