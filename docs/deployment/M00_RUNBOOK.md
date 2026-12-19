# M00 local infrastructure runbook

Use Docker Desktop in Linux-container mode. Start from a trusted checkout of RESQBRIDGE and use only synthetic fixtures. Python and Node application versions come from pinned images. Host Python is only needed for the optional environment and acceptance helpers.

## Start

From the repository root in PowerShell:

```powershell
python -B scripts/m00_test_environment.py
docker compose --env-file .venv/m00-test.env -f compose.yaml -f compose.test.yaml build api web
docker compose --env-file .venv/m00-test.env -f compose.yaml -f compose.test.yaml up -d --no-build --wait db api web
docker compose --env-file .venv/m00-test.env -f compose.yaml -f compose.test.yaml run --rm --no-deps acceptance
```

Open http://127.0.0.1:5173. Liveness checks the process. Readiness checks database identity, role and the PostGIS extension. Only the frontend port is published. Backend and database use only a per-environment internal network. The static frontend proxy also joins an ingress bridge so Docker Desktop can publish its loopback port. The bootstrap database user is used only in the database container. Migrations run using a separate role. The API role cannot perform migrations or modify consumer receipts.

The helper creates four independent ignored environment files. Existing files are preserved. Use separate credentials and ports for each project. Do not print Compose's expanded environment or share local credential files. Use mock-only settings. Do not reuse these credentials for non-synthetic systems.

## Verify and recover

```powershell
python -B scripts/m00_runtime_checks.py
docker compose --env-file .venv/m00-test.env logs --tail 30 api web
docker compose --env-file .venv/m00-test.env stop
```

The acceptance helper starts four synthetic stacks. It checks a controlled cross-project connection, stops and restarts only the test database, and restores a temporary clone within that verified test database server. It preserves the original test volume and compares sentinels in all four environments. Run it only on a disposable local M00 test workspace. For application rollback, keep known-good pinned images, restore their Compose settings and check readiness and fixture evidence before resuming. Files and volumes for unrelated projects are outside this procedure.

Run backend tests with `uv sync --locked` and `uv run --locked pytest` from `backend/`. Run `npm ci`, `npm run build`, `npm run lint` and `npm test` from `frontend/` using Node 22. Install the Playwright Chromium and Firefox builds, then run `npm run e2e` while the isolated test frontend is ready. The M00 shell exposes no domain commands. M01 owns user-dependent migrations and M16 owns simulated communications.
