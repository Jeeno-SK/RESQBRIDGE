# Container deployment and installation runbook

**DRAFT — PENDING ARCHITECTURE APPROVAL**

This runbook is proposed for M00. Use Docker Desktop or another approved Compose host. Keep Python and Node in containers where feasible. Verify CLI availability, engine access and local port availability before setup. Choose image families below and verify exact versions and digests in M00. Use independent database credentials, volumes and Compose project identities for development, test, demo and simulation. See [isolation](../database/SIMULATION_ISOLATION.md).

| Component | Proposed family | Verification in M00 |
|---|---|---|
| Backend | Python 3.12, Django 5.2 LTS, DRF, uv | Locked build, migrations, Django checks and tests |
| Database | PostgreSQL 17 and PostGIS 3.5 | Extension query, spatial fixture and restore |
| Frontend | Node 22, React 19, TypeScript and Vite | npm lock install, build, type checks and browser tests |
| Orchestration | Docker Compose | Engine, network and health verification on target host |

1. Start from a reviewed checkout. Select the environment and configure database target, allowed origins, cookie policy, mock-only mode and scoped secrets. Use separate credentials for migration and runtime. Never put secrets in fixture or config examples.
2. Build backend and frontend from reviewed uv and npm locks inside containers. Pin base image digests once verified. Require health on the database before the migration job and backend readiness before exposing frontend access.
3. Confirm environment identity, run only its approved migration chain and seed deterministic synthetic data. Start API, frontend and outbox worker. Deny external emergency endpoints and pause workers on configuration failure.
4. Smoke test liveness and readiness, English and Tamil, synthetic receipt labels and outbound denial. Use a disposable test override for CI. Demo with verified synthetic records and a visible simulation banner. Explain that server receipt is only server receipt.
5. Stop the isolated demo or simulation and retire fixtures only through its reviewed reset process. Check scope and independent sentinel before and after reset.

CI proposals cover lock validation, tests, contract drift, image scanning, artifact checksums and reviewed release promotion. Deploy health probes and redacted metrics for latency, queue age, errors and worker retries. Preserve scoped correlation IDs. Backup per environment, verify restore into disposable matching scope before promotion, and retain backups under D04 policy. On failure, stop affected workers, restore known good artifacts and review migration reversibility before rollback.
