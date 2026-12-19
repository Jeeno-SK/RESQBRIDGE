# M05 acceptance record

Scope is the owner-approved `m05` development profile based on `develop`
`93189c7`. PostgreSQL fixtures use separate synthetic volumes. The original
`mvp` profile still boots through M13 without creating the M05 table on a
fresh instance. The full-profile M15 obligation remains mandatory.

| Acceptance case | Verification |
| --- | --- |
| TC-M05-001 | HTTPS draft reload restores the original content. |
| TC-M05-002 | Offline queue and reload preserve the original client UUID. |
| TC-M05-003 | Exercise draft, queued, synchronizing, received, failed and expired labels. |
| TC-M05-004 | Interrupt an intake response after commit and retry with the same UUID. |
| TC-M05-005 | Assert one report, one replay record, one audit record and one outbox event under concurrent PostGIS replay. |
| TC-M05-006 | Recover the committed receipt with the original proof. Reject changed content and wrong or missing proof. |
| TC-M05-007 | Clear session cookies before reconnecting. Preserve the queued payload and resume only after signing in again with the same reporter scope. API tests reject changed accounts and missing organization scope. |
| TC-M05-008 | Advance an isolated fixture to expiry and verify local payload and retry cleanup. |
| TC-M05-009 | Compare the local queue and confirmed receipt. Inspect the service worker cache for public shell routes and assets only. |

Run the M05 browser cases in both Chromium and Firefox with
`node frontend/scripts/offline-live-smoke.mjs` on the profile's HTTPS demo.
`backend/tests/test_offline_sync.py` verifies API and release profile
behavior. Run `python -m tests.postgres_offline_acceptance` inside the isolated
`m05` API container with a synthetic intake organization. For an upgrade,
start the accepted MVP on a separate PostGIS volume, create a synthetic M03
report, then run `bootstrap_release` with `m05`. Verify that authorized
replay returns the same report ID and retains its audit and outbox event IDs.
The original profile can resume service with the additive table in place.

A new browser loads the HTTPS shell online before it can reload offline.
Losing the only copy of anonymous proof after an uncertain submission
requires the queue to fail closed.

## Verification results

- Chromium 160.0.8195.19 and Firefox 162.0 passed the HTTPS M05 acceptance suite.
- Clean PostGIS bootstrap, concurrent replay with runtime privileges, and the
  v0.1.0 upgrade passed. The upgrade retained the pre-existing report and its
  outbox identity, and authorized replay generated one M05 ledger record.
- Backend pytest passed all 79 cases. Ruff lint and format, Django migration
  drift, TypeScript, the production frontend build, ESLint and all seven
  frontend unit tests passed.

Owner acceptance and merge remain pending.

The owner accepted this module for inclusion in the Stage 3 integration PR.
The original standalone PR record above captures its status at verification.
Stage 3 merge acceptance is a separate gate.
