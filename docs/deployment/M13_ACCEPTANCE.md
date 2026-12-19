# M13 synthetic resource coordination

Use M13 with the accepted M07 incident lifecycle, M12 reviewed decisions,
and the optional M16 mock worker. The resource registry, assignments,
delivery, and acknowledgement are simulation records.

## Start and exercise M13

1. Prepare the loopback certificates and Compose TLS overlay using the
   [M12 setup](M12_ACCEPTANCE.md#start-the-stack). Use an unused private subnet
   and save the overlay as `.venv/m13-tls/compose.yaml`.
2. From the repository root, start a disposable synthetic project. The
   migration role runs `bootstrap_m13`. The communications service is optional
   for assignments and is included here to exercise the separate M16 workflow.

   ```powershell
   $env:RESQ_RELEASE_PROFILE = 'mvp'
   $env:RESQ_WEB_PORT = '5213'
   $stack = @('compose', '--env-file', '.venv/m00-test.env', '-p', 'resq-m13-live', '-f', 'compose.yaml', '-f', '.venv/m13-tls/compose.yaml')
   docker @stack up -d --build --wait web communications
   ```

3. Follow the [synthetic M16 identity setup](M16_ACCEPTANCE.md#workflow) with a
   dispatcher and a distinct active **responder** in the same synthetic intake
   organization. Save the responder's **membership UUID** for the fixture.
4. Open `https://127.0.0.1:5213`. Submit a synthetic witness report, review its
   location, link it in M07 and verify the incident. Open its M12 workspace
   and record a reviewed decision. Under **Simulated resource coordination**,
   register a synthetic resource. Select that resource and decision, enter
   the responder membership UUID, and propose the assignment. Select
   **Reserve resource** and copy the displayed assignment ID.
5. In a separate authenticated responder session, open the ID under
   **Simulated assignment access**. Accept, start, then complete the assignment.
   In the dispatcher workspace, refresh the resource inventory and check that
   the reservation is released and the resource's availability follows its
   current online or offline state. Reload and verify actor-attributed history.
6. Optionally queue and acknowledge an M16 message against the same decision.
   The message may be acknowledged while the assignment is still reserved.
   Resolve the incident in M07 and try closing it while an assignment is open.
   Close it after completing or cancelling every open assignment.

For automated HTTPS verification, set `RESQ_BROWSER_URL`,
`RESQ_M13_SENDER`, `RESQ_M13_RESPONDER`, `RESQ_M13_MEMBERSHIP`, and
`RESQ_M13_PASSWORD` with isolated synthetic credentials and a shared fixture
password. Run `node scripts/resource-live-smoke.mjs` from `frontend`.

## Approved contract changes

- API-062 requires `responder_id`, an active same-organization responder
  membership UUID. The same requesting dispatcher, resource, decision, and
  responder identify a replay. A new decision can propose a fresh assignment
  after a previous reservation is released.
- API-058 through API-060 report effective availability and the active
  reservation reference. API-061 includes actor, prior state and reason.
- API-091 reads one assignment with its current state, permitted actions,
  and immutable history. Access is limited to authorized same-organization
  dispatchers and the exact active intended responder. The reference alone
  grants no access.
- Assignment creation is a proposal. The dispatcher reserves or cancels.
  The exact responder accepts or declines the reservation and can start
  and complete an accepted assignment. M07 closes only after the M13 owner
  check proves that no proposed, reserved, accepted or active assignment
  remains. That check shares the organization transaction lock with every
  M13 assignment write.

## Acceptance evidence

| Gate | Executable verification |
| --- | --- |
| TC-M13-001 through TC-M13-007 and API-TC-058 through API-TC-063 | API tests and the live HTTPS resource workflow |
| DB-TC-028 through DB-TC-030 | `python -m tests.postgres_resource_acceptance clean` and `upgrade` on separate PostGIS projects |
| M07 closure and M16 separation | API lifecycle and HTTPS tests |
| API-TC-091 | Scoped assignment status, exact responder denial, and persisted history |

### Results

- 76 backend tests and 7 frontend tests passed. Ruff, ESLint, TypeScript,
  Vite and migration drift checks passed.
- PostgreSQL/PostGIS clean and M16 upgrade runs passed. Two simultaneous
  reservations produced exactly one winner and one structured conflict.
  SQL constraints, actor history, runtime privileges, release, and
  subsequent re-reservation passed.
- The HTTPS workflow passed in Chromium 160.0.8195.19 and Firefox 162.0.
  M16 acknowledgement left the assignment reserved until the exact
  responder accepted it. Completing the assignment released the resource,
  enabled M07 closure, and retained actor history after reload.
- M00 isolation, dependency recovery, backup and rollback checks passed.
  M00-M04, M07, M12 and M16 PostgreSQL and browser regressions passed.

The owner accepted M13 for the nine-module MVP. [PR #11](https://github.com/Jeeno-SK/RESQBRIDGE/pull/11) merged into
`develop` at `393e57130ffb17c2d4f787d1b57027c2d85480f1`. [Post-merge CI](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/50366935855) records backend and frontend verification.
