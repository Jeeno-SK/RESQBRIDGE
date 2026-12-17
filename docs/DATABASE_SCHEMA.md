# Database schema

**DRAFT — PENDING ARCHITECTURE APPROVAL**

Use PostgreSQL as the authoritative database and PostGIS for spatial information.

Each database entity must have one clearly identified owning module.

Original witness reports must be preserved. Corrections must be represented through addenda.

Incident reconciliation must preserve the provenance of linked reports.

Report-to-incident linking must be reversible and human-reviewed.

Use transactions, foreign keys, uniqueness constraints, idempotency records and appropriate indexes.

The approved field-level design is in the catalog. Migration and runtime behavior remain unverified.

## Ownership boundaries

M00 owns outbox infrastructure and M16 owns communication workflows. M07 proposes `incidents` as the UIR identity. Constituent domains retain their records. Write permissions, transaction scope, idempotency scope, constraints and indexes require approval.

M05 keeps queued reports in IndexedDB with a stable client UUID. Local persistence cannot establish server receipt. Simulation storage must be separate.

## Proposed single-owner inventory

Use approved selectors for reads and owner services for writes. M05 client synchronization records reside in IndexedDB outside this inventory. M03 must independently preserve original UUID uniqueness before M05 coordinates retries. M18 introduces no stored projection without approval.

| Owner | Proposed entities |
|---|---|
| [M00](modules/M00-infrastructure.md) | outbox_events, consumer_receipts |
| [M01](modules/M01-identity.md) | users, organizations, memberships |
| [M02](modules/M02-security-audit.md) | audit_events, security_events |
| [M03](modules/M03-witness-reporting.md) | reports, report_addenda, attachments, report_receipts |
| [M04](modules/M04-location-resolution.md) | location_observations, location_resolutions |
| [M05](modules/M05-offline-sync.md) | idempotency_records |
| [M06](modules/M06-ai-assistance.md) | ai_jobs, ai_suggestions |
| [M07](modules/M07-incident-reconciliation.md) | incidents, incident_reports, match_candidates, incident_events |
| [M08](modules/M08-hazard-intelligence.md) | hazard_observations |
| [M09](modules/M09-victim-management.md) | victims, victim_observations |
| [M10](modules/M10-guidance.md) | guidance_articles, guidance_versions |
| [M11](modules/M11-volunteer-coordination.md) | volunteer_profiles, qualifications, volunteer_tasks |
| [M12](modules/M12-dispatch-center.md) | dispatch_decisions |
| [M13](modules/M13-resource-coordination.md) | resources, resource_status_events, assignments |
| [M14](modules/M14-hospital-readiness.md) | hospitals, hospital_capabilities, readiness_snapshots, hospital_access_grants |
| [M15](modules/M15-hospital-handover.md) | handovers, handover_versions, handover_acknowledgements |
| [M16](modules/M16-communications.md) | messages, delivery_attempts, message_acknowledgements |
| [M17](modules/M17-integration-adapters.md) | integration_configs, external_references, integration_attempts |
| [M18](modules/M18-analytics.md) | None. Read-only |
| [M19](modules/M19-workflow-simulator.md) | simulation_runs, scenario_definitions, simulation_results |


## Step 2.4.3 — review guide

45 original entities plus two owner-approved additions — M03 report_receipts and M00 consumer_receipts. No renames, removals or runtime schema changes. Use the catalog IDs across the field, integrity and access path documents. PostgreSQL 17 with PostGIS 3.5 is proposed alongside Python 3.12 and Django 5.2 LTS migrations. Use UUID primary keys, UTC instants, synthetic fixtures and isolated environments. Runtime compatibility and locks await M00.

M01 identity must be planned before migration. No later domain table is required for M03 capture. Human-reviewed associations anchor M07. Cross-domain commands use owner services, local transactions and the M00 outbox. M16 owns simulated communications. M18 reads authorized data only.

- [Constraints](database/CONSTRAINTS.md)
- [Data Lifecycle](database/DATA_LIFECYCLE.md)
- [Database Test Specifications](database/DATABASE_TEST_SPECIFICATIONS.md)
- [Entity Catalog](database/ENTITY_CATALOG.md)
- [Er Diagrams](database/ER_DIAGRAMS.md)
- [Field Specifications](database/FIELD_SPECIFICATIONS.md)
- [Indexes](database/INDEXES.md)
- [Migration Plan](database/MIGRATION_PLAN.md)
- [Offline Storage](database/OFFLINE_STORAGE.md)
- [Relationships](database/RELATIONSHIPS.md)
- [Schema-Catalog](database/schema-catalog.json)
- [Schema Change Register](database/SCHEMA_CHANGE_REGISTER.md)
- [Simulation Isolation](database/SIMULATION_ISOLATION.md)
- [State Machines](database/STATE_MACHINES.md)
- [Transactions](database/TRANSACTIONS.md)

## Design references

Review the [Django custom user migration constraint](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/), [Django field behavior](https://docs.djangoproject.com/en/5.2/ref/models/fields/), [PostGIS proximity semantics](https://postgis.net/docs/ST_DWithin.html), [PostgreSQL partial indexes](https://www.postgresql.org/docs/17/indexes-partial.html) and [OWASP token handling principles](https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html). These references inform the proposal without certifying compatibility.

## Steps 2.4.4–2.4.6

[REST projection mappings](api/OPERATIONS.md) reference the existing schema proposal. Receipt recovery and relationship changes remain pending in [security decisions](security/DECISIONS.md).

E48 hospital_access_grants is owner-approved and owned by M14.

M01 applies [SC-13](database/SCHEMA_CHANGE_REGISTER.md#sc-13-m01-provisioning-provenance).
The protected provisioning tables retain operator attribution. Apply identity's
custom account in its first migration. Apply database sessions before identity
runtime privilege restrictions.
