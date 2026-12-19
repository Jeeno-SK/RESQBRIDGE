# RESQBRIDGE

RESQBRIDGE is a research prototype for road incident reporting and simulated
emergency coordination. The nine-module MVP uses synthetic data and mock
delivery. A witness receipt confirms that the report was saved. It does not
indicate that emergency services were contacted.

## Implemented modules

| Module | Capability |
| --- | --- |
| M00 | Isolated Compose environments, readiness checks, PostgreSQL/PostGIS and a transactional outbox |
| M01 | Session authentication, organization membership and scoped roles |
| M02 | Request protection, correlation IDs and transactional audit evidence |
| M03 | English and Tamil witness intake, receipt access, corrections and private attachments |
| M04 | Original, normalized and human-reviewed location evidence with provenance and uncertainty |
| M07 | Potential duplicate matching, explicit report links and the Unified Incident Record lifecycle |
| M12 | Dispatcher queue, scoped search, evidence comparison, timelines and reviewed decisions |
| M16 | Mock messages, durable delivery attempts, capped retries and exact-recipient acknowledgement |
| M13 | Synthetic resource inventory, atomic reservation, responder acceptance and attributed status history |

M07 closure requires an authorized check that no open M13 assignment remains.
M16 acknowledgement and M13 assignment acceptance are independent actions.

## Architecture

The React and TypeScript frontend uses Vite and talks to the Django API through
a same-origin proxy. PostgreSQL/PostGIS stores spatial evidence and workflow
records. The migration and runtime database roles have separate privileges.
Business changes, required audit records and outbox events commit together
where the domain operation requires them. The mock worker runs on the internal
network alongside the API and database.

See the [approved MVP profile](docs/HACKATHON_MVP_PROPOSAL.md), [API contract](contracts/openapi.yaml),
[event catalog](contracts/events/event-catalog.json) and [security model](docs/SECURITY_MODEL.md).

## Stage 3 demo

Select the cumulative `stage3` profile for all 13 Stage 3 modules.
The [PowerShell runbook](docs/deployment/STAGE3_RUNBOOK.md) covers isolated
configuration, trusted HTTPS, mock communications, demo accounts and restart.

## Install and run locally

Use Docker Desktop in Linux-container mode, PowerShell and Python for the
local environment helper. Run the following from the repository root.
The helper creates ignored synthetic configuration files and preserves existing
files. Use a separate disposable project for test runs.

```powershell
python -B scripts/m00_test_environment.py
docker compose --env-file .venv/m00-test.env -p resqbridge-mvp -f compose.yaml -f compose.test.yaml up -d --build --wait web
```

Open [the local smoke environment](http://127.0.0.1:5173). Compose applies the
MVP migrations through `bootstrap_m13`. If port 5173 is occupied, set
`RESQ_WEB_PORT` to an unused loopback port before starting Compose. Use the
HTTPS setup below for browser location, private receipt handling, and the
authenticated end-to-end demo.

The landing page offers witness reporting and account access. After sign-in,
use **My workspace** for account and role-scoped tools and **Witness reporting**
to return to your report. Dispatcher access opens the incident queue, location
review, and incident review. A message or assignment shared with its intended
recipient opens through **Message & assignment access**.

### HTTPS demo

Prepare a trusted loopback certificate and matching key using the
[M12 TLS setup](docs/deployment/M12_ACCEPTANCE.md#start-the-stack). Save the
M13 overlay at `.venv/m13-tls/compose.yaml` and adjust the volume mount to point
to your certificate directory. Use unused private subnets and keep the proxy
address and trusted proxy setting aligned. Keep all local certificates,
credentials and environment files outside Git.

```powershell
$env:RESQ_RELEASE_PROFILE = 'mvp'
$env:RESQ_WEB_PORT = '5213'
$demo = @('compose', '--env-file', '.venv/m00-test.env', '-p', 'resq-m13-live', '-f', 'compose.yaml', '-f', '.venv/m13-tls/compose.yaml')
docker @demo up -d --build --wait web communications
```

1. Open [the HTTPS demo](https://127.0.0.1:5213). Provision an isolated intake
   organization and synthetic dispatcher and responder accounts using the
   [M13 runbook](docs/deployment/M13_ACCEPTANCE.md#start-and-exercise-m13).
2. Submit nearby synthetic witness reports. Normalize and review the location
   in M04. Select **Use reviewed location in an incident**, compare match
   candidates, and link the reports explicitly. Verify the incident.
3. Open the M12 dispatcher queue, inspect provenance, and save a reviewed
   coordination decision. Register and reserve a synthetic resource against
   that decision and the intended responder membership.
4. In a separate responder session, open the assignment ID, accept it, start
   it and complete it. Optionally send and acknowledge a mock M16 message
   against the same decision. Its acknowledgement has no effect on the
   assignment lifecycle.
5. Confirm resource release and actor-attributed history after reload.
   Resolve and close the incident once all open assignments are cleared.

Use `docker @demo stop communications web api db` to stop the demo while
retaining its database and attachment volumes.

### M05 offline development demo

Reuse the HTTPS setup above with a separate Compose project, isolated test
credentials, unused subnets and a free loopback port. Set
`RESQ_RELEASE_PROFILE=m05` before building and starting the stack. Compose
builds the matching frontend and runs the additive M05 bootstrap after M13.

1. Open the HTTPS loopback URL while online so the browser can install the
   public app shell. For signed-in replay, sign in as the synthetic reporter
   with one active organization scope.
2. Enter a synthetic witness draft, set the browser offline, and reload.
   Queue the draft and reload again. The offline reports section shows the
   original queued item and a pending server receipt.
3. Restore connectivity. Wait for **Server received**, then use **Open
   receipt** for the existing M03 workflow. Anonymous receipt access depends
   on the original proof held in page memory.

Run `node frontend/scripts/offline-live-smoke.mjs` with `RESQ_BROWSER_URL`,
`RESQ_M03_REPORTER` and `RESQ_M03_PASSWORD` set for the isolated HTTPS stack.
See the [M05 acceptance record](docs/deployment/M05_ACCEPTANCE.md).

### M08 scene hazard development demo

Use the HTTPS setup above with a separate Compose project, synthetic test
credentials, unused subnets, and a free loopback port. Set
`RESQ_RELEASE_PROFILE=m08` before building and starting the stack. Compose
builds the M08 frontend and adds the hazard table after the M13 bootstrap.

1. Sign in as a synthetic dispatcher. Create an incident under **Incident
   reconciliation**, then select it in the **Dispatcher command center**.
2. In **Scene hazards**, record two conflicting synthetic observations with
   their own evidence sources and observation times. Use a linked witness
   report when the observation refers to one.
3. Mark one observation reviewed and the other disputed. Add a correction
   to one observation, then reload the incident to see the original and its
   linked correction. Manual review works without AI.

Run `node frontend/scripts/hazard-live-smoke.mjs` with `RESQ_BROWSER_URL`,
`RESQ_M08_DISPATCHER`, `RESQ_M08_REPORTER` and `RESQ_M08_PASSWORD` set for
the isolated HTTPS stack. See the [M08 acceptance record](docs/deployment/M08_ACCEPTANCE.md).

### M09 multi-victim development demo

Use the HTTPS setup above with a separate Compose project, isolated
synthetic credentials, and a free loopback port. Set
`RESQ_RELEASE_PROFILE=m09` before building and starting the stack.

Sign in as a synthetic dispatcher, open an incident in **Dispatcher command
center**, and register two aliases in **Synthetic victims**. Select the
second alias, record two non-diagnostic observations, and switch between
victims to compare their **Handover preparation** summaries. A responder can
open the same panel from an accepted or active simulated assignment.

Run `node frontend/scripts/victim-live-smoke.mjs` with the isolated HTTPS
URL in `RESQ_BROWSER_URL` and the M13 fixture variables `RESQ_M13_SENDER`,
`RESQ_M13_RESPONDER`, `RESQ_M13_MEMBERSHIP`, and `RESQ_M13_PASSWORD`.
See the [M09 acceptance record](docs/deployment/M09_ACCEPTANCE.md).

### M10 guidance development demo

Use the HTTPS setup above with a separate Compose project and synthetic
credentials. Set `RESQ_RELEASE_PROFILE=m10` and set
`RESQ_GUIDANCE_PUBLISHER_CODE` to the existing synthetic publisher
organization's code before building and starting the stack.

1. As an administrator of the publisher organization, open **Guidance
   publication**. Create an article, save a synthetic English or Tamil
   draft, and select **Approve**, then **Publish**.
2. Open `/guidance/` and switch languages. Only published text for the
   selected language appears. Publish a new revision to replace the old
   one while keeping both in review history.
3. Load the reader once online, then reload offline. The bilingual notices
   remain available and published articles require reconnection.

Run `node frontend/scripts/guidance-live-smoke.mjs` with `RESQ_BROWSER_URL`,
`RESQ_M02_ADMIN` and `RESQ_M02_PASSWORD` for the isolated HTTPS demo. See
the [M10 acceptance record](docs/deployment/M10_ACCEPTANCE.md).

## Verification

From `backend/`:

```powershell
uv sync --locked --python 3.12
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python manage.py makemigrations --check --dry-run --settings=config.test_settings
uv run --locked pytest
```

From `frontend/` with Node 22.12 or later in the Node 22 series:

```powershell
npm ci
npm test
npm run lint
npm run build
npx playwright install chromium firefox
```

See the [M00 runbook](docs/deployment/M00_RUNBOOK.md) for isolation, recovery and
rollback checks, the [M13 acceptance record](docs/deployment/M13_ACCEPTANCE.md)
for PostGIS and HTTPS workflows, and the [development status](docs/DEVELOPMENT_STATUS.md)
for module acceptance evidence. See the [changelog](CHANGELOG.md) for release notes.

## Limitations and roadmap

This MVP supports local synthetic workflows. It does not provide live dispatch,
real outbound communication, medical advice, hospital coordination, offline
intake, AI triage or workflow analytics. Witness intake supports English and
Tamil. Later dispatcher and coordination panels predominantly use English.

M15 is explicitly deferred in the MVP release profile. The full-profile mock
worker requires a registered M15 consumer and fails closed while that handler
is unavailable. Deferred features and any real-world deployment require their
own approval and verification. See the [module registry](docs/MODULE_REGISTRY.md)
for the roadmap.
