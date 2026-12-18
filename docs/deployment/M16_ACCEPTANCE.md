# M16 simulated communications

## Workflow

M16 uses M01 sessions, M02 audit, reviewed M07 incidents, M12 coordination decisions
and the M00 outbox. The only message template is `incident_review`. Processing is
local to the worker and the isolated database. A simulated delivery and an
acknowledgement by the exact active recipient are separate facts.

1. Use the [M12 HTTPS setup](M12_ACCEPTANCE.md#start-the-stack). Set
   `RESQ_RELEASE_PROFILE=mvp` in the shell before starting the API and worker.
   The MVP Compose configuration applies `bootstrap_m13`, which includes the
   M16 migrations, using the migration role. Use a fresh
   disposable synthetic project with separate credentials.
2. Start the HTTPS frontend and the mock worker from the repository root.

   ```powershell
   $env:RESQ_RELEASE_PROFILE = 'mvp'
   $env:RESQ_WEB_PORT = '5216'
   $stack = @('compose', '--env-file', '.venv/m00-test.env', '-p', 'resq-m16-live', '-f', 'compose.yaml', '-f', '.venv/m16-tls/compose.yaml')
   docker @stack up -d --build --wait web
   docker @stack up -d --no-build communications
   ```

   The local overlay uses the same TLS paths and proxy scheme as M12 with
   unused subnets. Keep the browser, API, migration process and worker on
   this disposable stack.
3. Provision one active dispatcher and a distinct active synthetic membership
   in the same intake organization through the migration shell. Record the
   recipient membership UUID. For example, after creating `org` using the
   M12 setup, run the following in the isolated Django migration shell.

   ```python
   from getpass import getpass
   from apps.identity.models import Membership, User

   sender = User.objects.create_user("m16-dispatcher", getpass("Synthetic sender password: "))
   receiver = User.objects.create_user("m16-recipient", getpass("Synthetic recipient password: "))
   Membership.objects.create(org=org, user=sender, role="dispatcher", state="active")
   membership = Membership.objects.create(org=org, user=receiver, role="reporter", state="active")
   print(membership.pk)
   ```
4. Submit synthetic witness material over HTTPS, review its location, open
   an incident and move it into review in M07. In M12 open the incident and
   record a simulated coordination decision. Select the decision in
   **Simulated incident communications**, enter the recipient membership ID,
   and select **Queue simulated message**. Copy the displayed message ID.
5. Use **Refresh message** to inspect delivery. In a separate browser session
   sign in as the intended recipient. In **Simulated message access**, enter
   the fixture's message ID, open the message, and select **Acknowledge
   simulated message** once delivered. Reload the dispatcher workspace to
   verify the persisted attempt history and acknowledgement timestamp.

For a deterministic acceptance run, keep the continuous worker stopped.
Supply the isolated URL, overlay, sender, recipient, recipient membership,
and password using `RESQ_BROWSER_URL`, `RESQ_M16_TLS_OVERLAY`,
`RESQ_M16_SENDER`, `RESQ_M16_RECIPIENT`, `RESQ_M16_MEMBERSHIP` and
`RESQ_M16_PASSWORD`. The automated fixture expects those two users to share
the supplied synthetic password. Run
`node scripts/communications-live-smoke.mjs` from `frontend`. The script
advances one worker cycle at a time and injects one failure for the selected
fixture message before retrying.

## Approved contracts

- API-075 accepts the M12 `decision_id`. The service resolves that decision's
  same-organization, same-incident `DispatchDecisionRecorded` event and
  deduplicates by event and recipient membership. Only an active dispatcher
  can queue a message, and the recipient membership must be active in that
  organization. Eligible states are under review, verified and coordinating.
- API-076 returns actual attempts and current state with retry eligibility,
  acknowledgement time and an ETag used by API-077 and API-078. Access is
  restricted to same-organization dispatchers or the exact active recipient.
  Message IDs from authorized responses may be shared within the synthetic
  exercise. The ID does not grant access.
- API-077 offers at most three delivery attempts. API-078 creates one
  acknowledgement and requires the exact active intended membership.
- The outbox snapshots mandatory consumers at event creation. Legacy delivery
  events retain M15. MVP delivery events explicitly defer it, even when later
  processed under the full profile. Full-profile events require a genuine
  M15 receipt, including after a profile change. The full worker fails startup
  until a mandatory M15 handler is registered. M15 is deferred in this MVP.

## Acceptance evidence

| Gate | Executable evidence |
| --- | --- |
| TC-M16-001 through TC-M16-007 and API-TC-075 through API-TC-078 | `backend/tests/test_communications.py` and live HTTPS browser flow |
| DB-TC-037 through DB-TC-039 | `python -m tests.postgres_communications_acceptance clean` and `upgrade` on separate disposable PostGIS projects |
| Profile changes, retry exhaustion, invalid configuration, missing handlers and rollback | `backend/tests/test_outbox.py` and PostgreSQL fixture |

### Results

- 74 backend tests and 7 frontend tests passed. Ruff, migration drift,
  ESLint and TypeScript/Vite build checks passed.
- PostgreSQL/PostGIS clean install and legacy upgrade passed. The checks
  covered concurrent creation, worker transitions and acknowledgement,
  protected history, schema constraints, legacy receipt preservation,
  immutable consumer snapshots, and full-profile completion with a
  transactional fixture consumer.
- The M16 live HTTPS flow passed in Chromium 160.0.8195.19 and Firefox
  162.0 with a retained mock failure followed by successful retry,
  exact recipient acknowledgement, and dispatcher reload.
- The actual full-profile worker rejected startup with no M15 handler.
  MVP processing stayed on an internal Docker network. M00 four-environment
  isolation, dependency recovery, backup/restore, and rollback passed.
- M00 spatial/outbox checks and M01-M04, M07, and M12 PostgreSQL and
  migration regressions passed. M00-M04, M07, and M12 browser regressions
  passed in both Chromium and Firefox.

The owner accepted M16 for the nine-module MVP. [PR #9](https://github.com/Jeeno-SK/RESQBRIDGE/pull/9) merged into
`develop` at `eb04f93e7dd789520e2856afc514729424769b8a`. [Post-merge CI](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/50329023929) records backend and frontend verification.
