# M02 security and audit runbook

Use the synthetic environments and isolated runtime and migration roles from the
[M00 runbook](M00_RUNBOOK.md). Compose runs `bootstrap_m02`, which applies M00,
M01 and M02 in order. M02 owns `audit_events`, `security_events` and the
ephemeral `security_rate_counters` table. The runtime role can append evidence
but PostgreSQL denies evidence updates, deletion and truncation.

## Request protection

Set `RESQ_RATE_WINDOW_SECONDS` to a whole number from 1 to 3600. The default is
60 seconds. Set optional `RESQ_RATE_BUDGETS` to a JSON object keyed by
`default` or by Django route name and HTTP method, such as `session:POST`.
Each override supplies positive integer `source`, `actor` and
`organization` budgets. M02 uses these default allowances per window:

| Route | Source | Actor | Organization |
|---|---:|---:|---:|
| General API | 120 | 90 | 60 |
| Session sign-in | 15 | 10 | 10 |
| CSRF bootstrap | 60 | 45 | 45 |

Set explicit `RESQ_ALLOWED_HOSTS` values. Wildcards and malformed hosts fail startup.

The source budget always applies to protected API routes. The actor must have
a current identity, and organization budgets require a verified applicable
scope. Health endpoints preserve independent liveness and readiness checks.
Counters are shared per environment, use keyed digests and expire at the end of
each window. The migration role can run `manage.py prune_rate_counters` to
remove expired counters. Schedule it in the isolated maintenance environment.

Specify exact trusted ingress IPs or dedicated proxy CIDRs as a comma-separated
`RESQ_TRUSTED_PROXIES` list. With an empty list the API uses the directly
observed peer. Proxy clients can share that peer budget in the stock Compose
deployment. The Vite proxy overwrites forwarded source data. Only trust an ingress
that sanitizes forwarding headers and whose API connection is inaccessible to
untrusted peers. Missing or invalid source data from a trusted proxy returns
400. Exhausted budgets return 429 with Retry-After. Unavailable enforcement
returns 503. Invalid policy aborts startup.

## Evidence access and acceptance

API-013 and API-014 require an active auditor membership. Use the organization
selector for multiple scoped memberships. Global platform grant evidence and
unscoped denials are outside tenant audit readers' access.

Use separate disposable Compose projects with `.venv/m00-test.env`.
Start `db` and run `migrate .venv/bin/python -m tests.postgres_security_acceptance clean`
through `docker compose run --rm --no-deps`. Run the same command with
`upgrade` in a fresh project. Then run `tests.postgres_identity_acceptance`
and `tests.postgres_acceptance` on a migrated test database with an empty outbox.
Start the live API and frontend. For `node scripts/security-audit-live-smoke.mjs`
from `frontend`, supply an admin and auditor in a synthetic organization via
`RESQ_M02_ADMIN`, `RESQ_M02_AUDITOR`, `RESQ_M02_PASSWORD`,
`RESQ_M02_AUDITOR_ID`, `RESQ_M02_ORG` and `RESQ_BROWSER_URL`.
Use fresh fixture memberships. Run the M00 and M01 browser scripts and the M00
four-environment regression as documented in their runbooks.
