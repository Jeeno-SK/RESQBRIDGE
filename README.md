# RESQBRIDGE

**DRAFT — PENDING ARCHITECTURE APPROVAL**

RESQBRIDGE is an road accident reporting and emergency coordination research prototype.

Its central concept is a Unified Incident Record (UIR), which connects witness reports, location observations, incident reconciliation, simulated emergency coordination, hospital readiness, structured handovers and workflow analytics.

The initial implementation targets a responsive web application with Progressive Web App capabilities, supporting English and Tamil.

Use synthetic data and simulated emergency workflows. No real emergency service integration is currently authorized.

## Documentation

Start with the [blueprint](docs/MASTER_BLUEPRINT.md), [module registry](docs/MODULE_REGISTRY.md) and [development status and decision history](docs/DEVELOPMENT_STATUS.md). The [engineering instructions](AGENTS.md) govern implementation.

Step 4-B is complete. M00 has local runtime evidence and pending hosted CI verification.

## Repository layout

- [Approved baseline](docs/ARCHITECTURE_BASELINE.md), [owner record](docs/ARCHITECTURE_APPROVAL.md) and [implementation readiness](docs/IMPLEMENTATION_READINESS.md)
- [Development status and decision history](docs/DEVELOPMENT_STATUS.md), [module registry](docs/MODULE_REGISTRY.md) and accepted ADRs in `docs/adr/`
- [API](docs/API_CONTRACTS.md), [database](docs/DATABASE_SCHEMA.md), [security](docs/SECURITY_MODEL.md), [test plan](docs/TEST_PLAN.md) and [deployment](docs/DEPLOYMENT.md)
- `contracts/` contains OpenAPI, versioned events and synthetic examples. Root engineering guidance is in [AGENTS.md](AGENTS.md).

The workspace contains approved architecture documents, contracts and the M00 backend, frontend, infrastructure and test foundations. AI is optional and human-reviewed. Real dispatch, real emergency contact and autonomous diagnosis are excluded. A receipt confirms server persistence only. See [mandatory M00 gates](docs/deployment/COMPATIBILITY.md).

Only a reviewed, credential-free root project .npmrc may be committed. Keep authentication in local or CI secret configuration.

## M00 local infrastructure

The M00 foundation is implemented in the worktree. See the [local runbook](docs/deployment/M00_RUNBOOK.md) and [acceptance evidence](docs/deployment/M00_ACCEPTANCE.md). These results do not authorize M01.
