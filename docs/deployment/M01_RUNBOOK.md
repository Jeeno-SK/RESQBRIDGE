# M01 identity runbook

Use the isolated synthetic Compose environments from the M00 runbook. The
Compose migration service runs `bootstrap_m01`, which applies the M00 outbox
migrations, then identity and Django auth/session migrations. Run it with the
environment's migration role. The runtime uses its separate database role.

## Operator provisioning

An infrastructure custodian provisions synthetic operator accounts through the
restricted migration environment, using `User.objects.create_user` and a
password entered interactively. Keep the operator UUID allowlist in
`RESQ_IDENTITY_OPERATORS` in that environment. Restrict command execution and
the migration credentials to authorized operators. The command also prompts
for the named operator's Django account password.

Use `manage.py provision_identity grant --operator UUID --recipient UUID` to
grant organization creation. Use the same command with `revoke` to revoke it.
A fresh issuance after revocation retains the prior grant record and its
revocation provenance. Operators cannot grant themselves access.

After the operator verifies an account's association with an organization,
use `manage.py provision_identity enroll --operator UUID --recipient UUID
--organization UUID --evidence UUID --role reporter`. The evidence UUID refers
to the protected verification record reviewed by the operator. The command
creates a pending membership and its provenance in one transaction. A scoped
administrator reviews and activates the membership. Never use the evidence
field for personal information.

Serve browser traffic over HTTPS with secure cookies. Preserve the host
through the same-origin proxy. The M00 loopback browser setup is for synthetic
local testing. Clear expired database sessions with Django's `clearsessions`
command. HTTP endpoints do not create accounts or expose operator evidence.

## Acceptance commands

Using a unique disposable Compose project per mode, start its database with
`docker compose --env-file .venv/m00-test.env -p PROJECT up -d --wait db`.
Build the current image with the same arguments and `build api web`. Then use
`run --rm --no-deps -e DJANGO_SETTINGS_MODULE=config.settings migrate .venv/bin/python -m tests.identity_migration_checks MODE`,
where MODE is `clean` or `upgrade`. The check requires an empty target and verifies
both migration idempotence and the expected schema. Upgrade installs the M00
outbox first and checks that its fixture survives.

On the migrated test project run
`run --rm --no-deps migrate .venv/bin/python -m tests.postgres_identity_acceptance`
and `run --rm --no-deps migrate .venv/bin/python -m tests.postgres_acceptance`.
Use an empty outbox for the M00 fixture. Run the live browser readiness checks
and the four-environment recovery suite as documented in the M00 runbook.

For the live identity browser check, start `api` and `web` in the disposable
test project. Use a synthetic account with an explicit organization creation
grant. Set `RESQ_M01_TEST_LOGIN`, `RESQ_M01_TEST_PASSWORD` and
`RESQ_BROWSER_URL` for the test process, then run
`node scripts/identity-live-smoke.mjs` from `frontend`. The test creates an
organization in each browser and leaves those fixtures in the disposable
database.
