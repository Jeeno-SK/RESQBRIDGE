# Environment boundaries from M00

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

Before any communication-capable component starts, require an explicit environment, matching database identity and expected role, synthetic-only configuration and disabled real adapters. Verify the connected database and role against deployment-controlled allowlists. Missing, ambiguous or mismatched values stop startup, migration, loading and reset. Never fall back to another database. A row flag is insufficient.

| Purpose | Proposed PostgreSQL database | Restricted operations |
|---|---|---|
| Development | resq_dev | Local synthetic fixtures and incremental migrations |
| Automated tests | resq_test | Disposable isolated test copy per worker |
| Demonstration | resq_demo | Reviewed synthetic seed and controlled refresh |
| Simulation | resq_sim | M19 scenario runs, isolated clone and reset only |

Use distinct scoped credentials and environment-specific network access. Remove shared connection privileges and deny other environments to each runtime role. Keep migration, fixture and reset authorities separate from runtime. Apply the same reviewed migration chain independently after preflight. Do not supply real adapter credentials or routes. Permit mock processing only and deny outbound emergency communication even on failure.

M19 records scenario_definitions, simulation_runs and simulation_results only in simulation execution storage. Use a versioned recipe, synthetic fixture checksum and repeatable seed. Compare expected and observed checkpoints. For reset verify simulation identity twice, stop workers, isolate the run, restore only its disposable clone and verify sentinel fixtures elsewhere remain unchanged using separate test supervision. Uncertain scope aborts reset. Never allow M19 a credential for any other environment. Keep backups per environment with isolated restore permissions and synthetic evidence expiry. Disposable test clones use fixture rebuilds. No production target is authorized.
