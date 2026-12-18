# M12 dispatcher verification and demonstration

M12 uses the accepted M07 incident identity, reconciliation commands and
lifecycle guard. Run all examples on a disposable, synthetic-only stack with
mock delivery. An M12 decision records simulated coordination intent.

## Start the stack

Follow the [M00 runbook](M00_RUNBOOK.md) to create ignored environment files.
Use a trusted loopback certificate and matching key at
`.venv/m12-tls/cert.pem` and `.venv/m12-tls/key.pem` with an IP subject
alternative name of `127.0.0.1`. Create `.venv/m12-tls/compose.yaml` using
the following overlay. Choose an unused private subnet if needed and keep the
trusted proxy address synchronized with the frontend address.

```yaml
services:
  api:
    environment:
      RESQ_TRUSTED_PROXIES: 10.254.210.20
  web:
    environment:
      RESQ_WEB_TLS_CERT: /tls/cert.pem
      RESQ_WEB_TLS_KEY: /tls/key.pem
      NODE_EXTRA_CA_CERTS: /tls/cert.pem
    volumes:
      - ./.venv/m12-tls:/tls:ro
    networks:
      isolated:
        ipv4_address: 10.254.210.20
      ingress: {}
    healthcheck:
      test: ["CMD", "node", "-e", "fetch('https://127.0.0.1:4173/api/v1/health/ready/').then(r => process.exit(r.ok ? 0 : 1)).catch(() => process.exit(1))"]
networks:
  isolated:
    ipam:
      config:
        - subnet: 10.254.210.0/24
```

From the repository root in PowerShell:

```powershell
$env:RESQ_WEB_PORT = '5212'
$stack = @('compose', '--env-file', '.venv/m00-test.env', '-p', 'resq-m12-demo', '-f', 'compose.yaml', '-f', '.venv/m12-tls/compose.yaml')
docker @stack up -d --build --wait web
```

The MVP Compose configuration applies `bootstrap_m13`, which includes the
M12 migrations, with the migration role. On a fresh disposable
database, create one synthetic intake organization and a dispatcher, using the
restricted migration environment. The password prompt leaves the password out
of shell history.

```powershell
docker @stack run --rm --no-deps migrate .venv/bin/python manage.py shell
```

```python
from getpass import getpass
from apps.identity.models import Membership, Organization, User

org = Organization.objects.create(code="m12-demo", display_name="M12 synthetic", intake=True)
dispatcher = User.objects.create_user("m12-dispatcher", getpass("Synthetic password: "))
Membership.objects.create(org=org, user=dispatcher, role="dispatcher", state="active")
```

## Walk through incident review

1. Open `https://127.0.0.1:5212`. Submit two synthetic witness reports at nearby
   coordinates and comparable observation times, with different road notes.
2. Sign in as the synthetic dispatcher. In **Location review**, normalize the
   first report and save a reviewed location. In **Incident reconciliation**,
   open an incident using that resolution, link both reports explicitly, and
   review the potential match.
3. Open **Dispatcher command center**. Search by incident ID, select the incident,
   compare the reported observations, and toggle the Original, Normalized and
   Reviewed map layers. Use **Incident reconciliation and lifecycle** for
   authorized lifecycle changes. The closure guard continues to require M13.
4. Record a simulated decision with rationale. Reload and confirm the actor,
   decision and rationale in the incident timeline. An authorized auditor can
   verify the decision ID in **Audit history**.

For the automated HTTPS workflow, install the locked frontend dependencies
and Playwright Chromium and Firefox. Export `RESQ_BROWSER_URL`,
`RESQ_M07_REVIEWER`, `RESQ_M07_PASSWORD` and `RESQ_VERIFY_M12=1` locally,
then run `node scripts/incident-live-smoke.mjs` from `frontend`.

Use two fresh disposable database projects for
`docker compose … run --rm --no-deps migrate .venv/bin/python -m tests.postgres_dispatch_acceptance clean`
and the same command with `upgrade`. Start each project's database first.
The upgrade fixture creates an incident on the M07 schema before applying M12.
Both modes assert repeat migrations, decision constraints, runtime privileges,
concurrent idempotency, one audit record and one outbox event.

## Traceability

| Gate | Verification |
| --- | --- |
| TC-M12-001–003 and API-TC-054 | Scoped queue, real status counts, expiry, wrong role, inactive membership, cursor binding, cross-organization search and direct object denials |
| TC-M12-004 and API-TC-056 | M03 witness submission through M04 resolution and M07 reconciliation, then dispatcher report comparison and original/normalized/reviewed location layers |
| TC-M12-005–008 and API-TC-055/057 | Ordered M07 history, attributed simulation decision, unchanged incident and source records, preserved rationale, stale write, CSRF, conflicting replay, audit and outbox rollback |
| DB-TC-027 | PostGIS clean migration, upgrade, integrity constraints, append-only runtime permissions and competing operations |

## Local evidence

- Backend suite passed 70 tests. Ruff and migration drift checks passed.
- Frontend suite passed 7 tests. ESLint and the TypeScript/Vite build passed.
- PostGIS passed clean M12 installation and M07 upgrade. The decision table
  retained append-only runtime permissions. Eight competing requests with
  two payloads and one operation UUID produced one decision, audit record
  and outbox event.
- The synthetic HTTPS workflow passed twice in Chromium 160.0.8195.19 and
  Firefox 162.0. It covered witness intake, location resolution, potential
  matching, explicit linking and reconciliation, the dispatcher queue,
  location layers, decision persistence and reload at desktop and mobile
  widths. M07 closure stayed guarded.
- M00 four-environment isolation, dependency recovery, restore and application
  rollback passed. M00-M04 and M07 live-browser regression suites passed.
  M01-M04 and M07 PostGIS clean and upgrade fixtures, M00 spatial and outbox
  checks, and M01 provisioning and last-admin concurrency passed.
- Browser checks also exercised an empty search, a failed queue load, and
  retry of a failed decision submission with the same operation UUID.

## Owner acceptance

The owner verified the running HTTPS demonstration and approved M12 for
acceptance and integration. [PR #8](https://github.com/Jeeno-SK/RESQBRIDGE/pull/8)
records the integration revision and hosted checks. The
[develop workflow history](https://github.com/Jeeno-SK/RESQBRIDGE/actions?query=branch%3Adevelop)
records post-merge verification.
