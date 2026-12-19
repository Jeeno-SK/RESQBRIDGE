# Migration planning graph

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

Before the first migration freeze AUTH_USER_MODEL to the M01 custom users model. In M00 provision isolated environments, enable and verify PostGIS before spatial fields, check compatibility and migrate only independent infrastructure. Do not apply auth-dependent migrations or enable dependent installed apps against a missing user model. In M01 create the custom user in its app’s first migration before dependents and session/auth integration. If the framework requires an earlier user stub, stop and obtain D09 approval. Do not run default auth migrations first.

The numbered order is the phase barrier including implementation prerequisites. Direct module FK parents are listed separately. Within a phase follow the table order below. Self-references use the same table. M18 has no owned migration. Introduce future relations on the later owner side. M19 full scenarios await all preceding modules.

Use Django versioned migrations per app. Expand with compatible nullable structures, backfill synthetic rows with historical models in restartable batches, validate constraints then tighten. Test empty install, previous draft upgrade, invalid rows, reverse on disposable copies where reversible and inspect actual FK, extension and index definitions. Schema rollback cannot recover discarded evidence. Restore an environment-matched snapshot when downgrade is unsafe. Load deterministic synthetic fixtures only after scope and schema checks.


| Phase | Module | Direct FK prerequisites | Within phase |
|---|---|---|---|
| 1 | M00 | — | outbox_events, consumer_receipts |
| 2 | M01 | — | users, organizations, memberships |
| 3 | M02 | M01 | audit_events, security_events |
| 4 | M03 | M01 | reports, attachments, report_receipts, report_addenda |
| 5 | M04 | M01, M03 | location_observations, location_resolutions |
| 6 | M05 | M01, M03 | idempotency_records |
| 7 | M07 | M01, M04, M03 | incidents, incident_reports, match_candidates, incident_events |
| 8 | M08 | M01, M07, M03 | hazard_observations |
| 9 | M09 | M01, M07 | victims, victim_observations |
| 10 | M10 | M01 | guidance_articles, guidance_versions |
| 11 | M12 | M01, M07 | dispatch_decisions |
| 12 | M16 | M01, M07, M00 | messages, delivery_attempts, message_acknowledgements |
| 13 | M13 | M01, M12 | resources, assignments, resource_status_events |
| 14 | M14 | M01 | hospitals, hospital_capabilities, readiness_snapshots, hospital_access_grants |
| 15 | M15 | M01, M09, M13, M14, M16 | handovers, handover_versions, handover_acknowledgements |
| 16 | M06 | M01, M03 | ai_jobs, ai_suggestions |
| 17 | M11 | M01, M07, M12, M16 | volunteer_profiles, qualifications, volunteer_tasks |
| 18 | M17 | M01, M13, M14 | integration_configs, external_references, integration_attempts |
| 19 | M18 | — | — |
| 20 | M19 | M01 | scenario_definitions, simulation_runs, simulation_results |

~~~mermaid
flowchart LR
  M01 --> M02
  M01 --> M03
  M01 --> M04
  M03 --> M04
  M01 --> M05
  M03 --> M05
  M01 --> M07
  M04 --> M07
  M03 --> M07
  M01 --> M08
  M07 --> M08
  M03 --> M08
  M01 --> M09
  M07 --> M09
  M01 --> M10
  M01 --> M12
  M07 --> M12
  M01 --> M16
  M07 --> M16
  M00 --> M16
  M01 --> M13
  M12 --> M13
  M01 --> M14
  M01 --> M15
  M09 --> M15
  M13 --> M15
  M14 --> M15
  M16 --> M15
  M01 --> M06
  M03 --> M06
  M01 --> M11
  M07 --> M11
  M12 --> M11
  M16 --> M11
  M01 --> M17
  M13 --> M17
  M14 --> M17
  M01 --> M19
~~~

E48 is created in M14 after hospitals and after M01 memberships and users. M15 checks grants through M14 selectors. No earlier module depends on E48.

## M05 after the accepted MVP

The `m05` release bootstrap applies the accepted sequence through M13 and
then `offline_sync.0001_initial`. The migration graph depends directly on
`identity.0002_protect_provenance` and
`witness_reporting.0002_protect_reporting_evidence`. M04 remains a module
prerequisite and provides no foreign key to the replay ledger. Existing MVP
databases add one table without rewriting reports, receipts, memberships,
location evidence or event obligations. The stable `mvp` path continues
through M13. Deployment rollback selects the MVP image and configuration
and leaves additive evidence in place.

The approved `m08` development profile applies `hazard_intelligence.0001_initial`
after the accepted M13 bootstrap. The migration depends on the M01, M03 and
M07 evidence migrations. It adds the M08 table, indexes, checks and runtime
privileges with existing evidence retained. To return to the MVP profile,
select `mvp` and leave the additive table in place.

The `m09` development profile adds `victim_management.0001_initial` after
M13. Its schema dependencies are M01 and M07. The accepted M13 service
provides the responder access check. The migration creates both evidence
tables, tenant-scope triggers, and append-only runtime privileges without
rewriting existing evidence. Returning to `mvp` leaves those tables in place.

The `m10` profile adds `guidance.0001_initial` after the accepted M13 bootstrap.
M01 supplies the organization and approver foreign keys. The migration adds
article and version tables, tenant topic uniqueness, language publication
uniqueness and protected approval provenance. Returning to `mvp` leaves
both tables intact.

## Stage 3 cumulative bootstrap

Run the existing MVP bootstrap first, then apply offline_sync,
hazard_intelligence, victim_management and guidance in that order.
Each add-on uses its existing migration and owner dependencies. The migration
role applies the plan. API and worker processes retain the runtime role.
