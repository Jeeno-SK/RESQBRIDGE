# M19 — Emergency Workflow Simulator

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## 1. Module identifier and name

M19 — Emergency Workflow Simulator

## 2. Purpose and objectives

Reproduce isolated scenarios and compare expectations with observed behavior.

## 3. Problem addressed

A reset or failure injection outside the simulation boundary could affect unrelated data.

## 4. Functional responsibilities

**Service boundary.** M00 enforces isolation from startup.

- Define synthetic accident scenarios.
- Execute controlled workflow simulations.
- Simulate duplicate reports.
- Simulate connectivity interruptions.
- Simulate resource reservation conflicts.
- Simulate stale hospital readiness.
- Simulate communication failures.
- Record scenario outcomes.
- Compare expected and actual prototype behavior.
- Support reproducible demonstration runs.

## 5. Explicit exclusions

Exclude changes to non-simulation environments. For full-system simulation, propose all preceding modules as implementation prerequisites.

Simulation safety infrastructure must already exist in M00. It must not be postponed until M19.

Do not claim real-world digital twin synchronization or validated emergency response improvement.

## 6. Actors and authorized users

Authorized simulation operators. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M19-001** — Define synthetic accident scenarios. The expected checkpoints agree across runs.
- **FR-M19-002** — Execute controlled workflow simulations. Execution stops before any outbound action.
- **FR-M19-003** — Simulate duplicate reports. The result records observed and expected report counts separately.
- **FR-M19-004** — Simulate connectivity interruptions. The run captures queued and resumed states.
- **FR-M19-005** — Simulate resource reservation conflicts. The observed conflict outcome is recorded against the expected one.
- **FR-M19-006** — Simulate stale hospital readiness. The result records whether stale information was labeled.
- **FR-M19-007** — Simulate communication failures. Failure is observable and zero real contacts occur.
- **FR-M19-008** — Record scenario outcomes. Each result belongs to its own run.
- **FR-M19-009** — Compare expected and actual prototype behavior. The comparison exposes both values and flags the difference.
- **FR-M19-010** — Support reproducible demonstration runs. The fixture reproduces the outcome and the non-simulation sentinel remains unchanged.

## 8. Mandatory implementation prerequisites

All preceding modules required by its approved simulation scenarios. Full-system proposal requiring approval — M00, M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11, M12, M13, M14, M15, M16, M17, M18.

## 9. Optional runtime integrations

Scenario-selected features for partial runs only.

## 10. Backend components and proposed files

Under `backend/apps/workflow_simulator/` use `__init__.py`, `apps.py`, `services.py` (validate_scenario), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/workflow-simulator/` propose `components/ScenarioRunner.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Use `schemas.ts` for client validation. Provide `pages/` for the full workflow.

## 12. Database entity ownership

simulation_runs, scenario_definitions, simulation_results. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — simulation_runs, scenario_definitions, simulation_results. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Define scenario, start isolated run, inspect results, reset simulation scope. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `validate_scenario`, `execute_run`, `compare_results`, `reset_run`.

Event boundary — SimulationStarted, SimulationCompleted, SimulationAborted. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Check M00 isolation → load synthetic fixture → execute scenario through owners → compare → record → reset only the isolated run.

## 16. Input validation and error handling

Reject missing scenario prerequisites, unsafe targets and ambiguous reset scope. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Scenario execution is reproducible.
- Simulation records remain isolated.
- External emergency communications are impossible in the prototype.
- Scenario results distinguish expected and observed behavior.
- Simulation reset does not affect non-simulation environments.

## 18. Failure handling and recovery behavior

Abort on isolation failure. Preserve observed differences and rerun from a clean synthetic fixture.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. Apply the [test plan](../TEST_PLAN.md). No case has run.

- **TC-M19-001** (FR-M19-001) — Run the same approved synthetic scenario twice. **AC-M19-001** — The expected checkpoints agree across runs.
- **TC-M19-002** (FR-M19-002) — Start with unsafe isolation configuration. **AC-M19-002** — Execution stops before any outbound action.
- **TC-M19-003** (FR-M19-003) — Replay a duplicate-report scenario. **AC-M19-003** — The result records observed and expected report counts separately.
- **TC-M19-004** (FR-M19-004) — Interrupt and restore the fixture connection. **AC-M19-004** — The run captures queued and resumed states.
- **TC-M19-005** (FR-M19-005) — Race two simulated reservations. **AC-M19-005** — The observed conflict outcome is recorded against the expected one.
- **TC-M19-006** (FR-M19-006) — Advance the simulation clock beyond the readiness policy. **AC-M19-006** — The result records whether stale information was labeled.
- **TC-M19-007** (FR-M19-007) — Inject a simulated communication failure. **AC-M19-007** — Failure is observable and zero real contacts occur.
- **TC-M19-008** (FR-M19-008) — Store results for two isolated runs. **AC-M19-008** — Each result belongs to its own run.
- **TC-M19-009** (FR-M19-009) — Supply a deliberately mismatched expectation. **AC-M19-009** — The comparison exposes both values and flags the difference.
- **TC-M19-010** (FR-M19-010) — Reset the isolated scenario and rerun. **AC-M19-010** — The fixture reproduces the outcome and the non-simulation sentinel remains unchanged.

## 20. Completion checklist and unresolved decisions

- [ ] Approve the service boundary and relevant [decisions](../DEVELOPMENT_STATUS.md) — D01, D03, D09, D10.
- [ ] Verify prerequisites, owner access and ScenarioRunner workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-085, API-086, API-087, API-088 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
