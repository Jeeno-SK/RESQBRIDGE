# Traceability matrix

The [M05 acceptance record](deployment/M05_ACCEPTANCE.md) maps TC-M05-001
through TC-M05-009 to the HTTPS browser, API and PostGIS verification.

The [M08 acceptance record](deployment/M08_ACCEPTANCE.md) maps TC-M08-001
through TC-M08-006 and API-TC-035 through API-TC-037 to backend, PostgreSQL
and HTTPS browser verification.

The [M09 acceptance record](deployment/M09_ACCEPTANCE.md) maps TC-M09-001
through TC-M09-006, API-TC-038 through API-TC-041, API-TC-092, and
DB-TC-020/021 to API, PostgreSQL, and HTTPS verification.

The [M10 acceptance record](deployment/M10_ACCEPTANCE.md) maps TC-M10-001
through TC-M10-006, API-TC-042 through API-TC-046, API-TC-093 and
DB-TC-022/023 to API, database and HTTPS browser verification.

**DRAFT — PENDING ARCHITECTURE APPROVAL**

Draft links from [requirements](REQUIREMENTS.md) to [checks](TEST_PLAN.md). Module references indicate scope only. Entity ownership and test completion cannot be inferred.

The [M04 acceptance record](deployment/M04_ACCEPTANCE.md) links FR-M04-001–007
to the executed API, browser and PostGIS checks, including DB-TC-010/011.

See the [M07 acceptance record](deployment/M07_ACCEPTANCE.md) for FR-M07-001–008,
API-TC-027–034 and DB-TC-015–018 evidence.

| Requirement | Relevant modules | Proposed check |
|---|---|---|
| R1 | M03, M04, M07, M12–M16, M18 | T1 |
| R2 | M03, M07 | T2 |
| R3 | M03, M04, M05 | T3 |
| R4 | M03, M06, M08 | T4 |
| R5 | M10–M17, M19 | T5 |
| R6 | M01, M02, M03 | T6 |
| R7 | M00, M16 and domain owners | T7 |

## Module-level mappings

Draft cases and criteria are defined in each linked specification and indexed in the [test plan](TEST_PLAN.md). Execution evidence and detailed operation mappings remain pending.

| Module | Requirement | Acceptance | Test |
|---|---|---|---|
| [M00](modules/M00-infrastructure.md) | FR-M00-001 | AC-M00-001 | TC-M00-001 |
| [M00](modules/M00-infrastructure.md) | FR-M00-002 | AC-M00-002 | TC-M00-002 |
| [M00](modules/M00-infrastructure.md) | FR-M00-003 | AC-M00-003 | TC-M00-003 |
| [M00](modules/M00-infrastructure.md) | FR-M00-004 | AC-M00-004 | TC-M00-004 |
| [M00](modules/M00-infrastructure.md) | FR-M00-005 | AC-M00-005 | TC-M00-005 |
| [M00](modules/M00-infrastructure.md) | FR-M00-006 | AC-M00-006 | TC-M00-006 |
| [M00](modules/M00-infrastructure.md) | FR-M00-007 | AC-M00-007 | TC-M00-007 |
| [M00](modules/M00-infrastructure.md) | FR-M00-008 | AC-M00-008 | TC-M00-008 |
| [M00](modules/M00-infrastructure.md) | FR-M00-009 | AC-M00-009 | TC-M00-009 |
| [M00](modules/M00-infrastructure.md) | FR-M00-010 | AC-M00-010 | TC-M00-010 |
| [M01](modules/M01-identity.md) | FR-M01-001 | AC-M01-001 | TC-M01-001 |
| [M01](modules/M01-identity.md) | FR-M01-002 | AC-M01-002 | TC-M01-002 |
| [M01](modules/M01-identity.md) | FR-M01-003 | AC-M01-003 | TC-M01-003 |
| [M01](modules/M01-identity.md) | FR-M01-004 | AC-M01-004 | TC-M01-004 |
| [M01](modules/M01-identity.md) | FR-M01-005 | AC-M01-005 | TC-M01-005 |
| [M01](modules/M01-identity.md) | FR-M01-006 | AC-M01-006 | TC-M01-006 |
| [M01](modules/M01-identity.md) | FR-M01-007 | AC-M01-007 | TC-M01-007 |
| [M02](modules/M02-security-audit.md) | FR-M02-001 | AC-M02-001 | TC-M02-001 |
| [M02](modules/M02-security-audit.md) | FR-M02-002 | AC-M02-002 | TC-M02-002 |
| [M02](modules/M02-security-audit.md) | FR-M02-003 | AC-M02-003 | TC-M02-003 |
| [M02](modules/M02-security-audit.md) | FR-M02-004 | AC-M02-004 | TC-M02-004 |
| [M02](modules/M02-security-audit.md) | FR-M02-005 | AC-M02-005 | TC-M02-005 |
| [M02](modules/M02-security-audit.md) | FR-M02-006 | AC-M02-006 | TC-M02-006 |
| [M02](modules/M02-security-audit.md) | FR-M02-007 | AC-M02-007 | TC-M02-007 |
| [M02](modules/M02-security-audit.md) | FR-M02-008 | AC-M02-008 | TC-M02-008 |
| [M03](modules/M03-witness-reporting.md) | FR-M03-001 | AC-M03-001 | TC-M03-001 |
| [M03](modules/M03-witness-reporting.md) | FR-M03-002 | AC-M03-002 | TC-M03-002 |
| [M03](modules/M03-witness-reporting.md) | FR-M03-003 | AC-M03-003 | TC-M03-003 |
| [M03](modules/M03-witness-reporting.md) | FR-M03-004 | AC-M03-004 | TC-M03-004 |
| [M03](modules/M03-witness-reporting.md) | FR-M03-005 | AC-M03-005 | TC-M03-005 |
| [M03](modules/M03-witness-reporting.md) | FR-M03-006 | AC-M03-006 | TC-M03-006 |
| [M03](modules/M03-witness-reporting.md) | FR-M03-007 | AC-M03-007 | TC-M03-007 |
| [M03](modules/M03-witness-reporting.md) | FR-M03-008 | AC-M03-008 | TC-M03-008 |
| [M03](modules/M03-witness-reporting.md) | FR-M03-009 | AC-M03-009 | TC-M03-009 |
| [M03](modules/M03-witness-reporting.md) | FR-M03-010 | AC-M03-010 | TC-M03-010 |
| [M04](modules/M04-location-resolution.md) | FR-M04-001 | AC-M04-001 | TC-M04-001 |
| [M04](modules/M04-location-resolution.md) | FR-M04-002 | AC-M04-002 | TC-M04-002 |
| [M04](modules/M04-location-resolution.md) | FR-M04-003 | AC-M04-003 | TC-M04-003 |
| [M04](modules/M04-location-resolution.md) | FR-M04-004 | AC-M04-004 | TC-M04-004 |
| [M04](modules/M04-location-resolution.md) | FR-M04-005 | AC-M04-005 | TC-M04-005 |
| [M04](modules/M04-location-resolution.md) | FR-M04-006 | AC-M04-006 | TC-M04-006 |
| [M04](modules/M04-location-resolution.md) | FR-M04-007 | AC-M04-007 | TC-M04-007 |
| [M05](modules/M05-offline-sync.md) | FR-M05-001 | AC-M05-001 | TC-M05-001 |
| [M05](modules/M05-offline-sync.md) | FR-M05-002 | AC-M05-002 | TC-M05-002 |
| [M05](modules/M05-offline-sync.md) | FR-M05-003 | AC-M05-003 | TC-M05-003 |
| [M05](modules/M05-offline-sync.md) | FR-M05-004 | AC-M05-004 | TC-M05-004 |
| [M05](modules/M05-offline-sync.md) | FR-M05-005 | AC-M05-005 | TC-M05-005 |
| [M05](modules/M05-offline-sync.md) | FR-M05-006 | AC-M05-006 | TC-M05-006 |
| [M05](modules/M05-offline-sync.md) | FR-M05-007 | AC-M05-007 | TC-M05-007 |
| [M05](modules/M05-offline-sync.md) | FR-M05-008 | AC-M05-008 | TC-M05-008 |
| [M05](modules/M05-offline-sync.md) | FR-M05-009 | AC-M05-009 | TC-M05-009 |
| [M06](modules/M06-ai-assistance.md) | FR-M06-001 | AC-M06-001 | TC-M06-001 |
| [M06](modules/M06-ai-assistance.md) | FR-M06-002 | AC-M06-002 | TC-M06-002 |
| [M06](modules/M06-ai-assistance.md) | FR-M06-003 | AC-M06-003 | TC-M06-003 |
| [M06](modules/M06-ai-assistance.md) | FR-M06-004 | AC-M06-004 | TC-M06-004 |
| [M06](modules/M06-ai-assistance.md) | FR-M06-005 | AC-M06-005 | TC-M06-005 |
| [M06](modules/M06-ai-assistance.md) | FR-M06-006 | AC-M06-006 | TC-M06-006 |
| [M06](modules/M06-ai-assistance.md) | FR-M06-007 | AC-M06-007 | TC-M06-007 |
| [M06](modules/M06-ai-assistance.md) | FR-M06-008 | AC-M06-008 | TC-M06-008 |
| [M06](modules/M06-ai-assistance.md) | FR-M06-009 | AC-M06-009 | TC-M06-009 |
| [M07](modules/M07-incident-reconciliation.md) | FR-M07-001 | AC-M07-001 | TC-M07-001 |
| [M07](modules/M07-incident-reconciliation.md) | FR-M07-002 | AC-M07-002 | TC-M07-002 |
| [M07](modules/M07-incident-reconciliation.md) | FR-M07-003 | AC-M07-003 | TC-M07-003 |
| [M07](modules/M07-incident-reconciliation.md) | FR-M07-004 | AC-M07-004 | TC-M07-004 |
| [M07](modules/M07-incident-reconciliation.md) | FR-M07-005 | AC-M07-005 | TC-M07-005 |
| [M07](modules/M07-incident-reconciliation.md) | FR-M07-006 | AC-M07-006 | TC-M07-006 |
| [M07](modules/M07-incident-reconciliation.md) | FR-M07-007 | AC-M07-007 | TC-M07-007 |
| [M07](modules/M07-incident-reconciliation.md) | FR-M07-008 | AC-M07-008 | TC-M07-008 |
| [M08](modules/M08-hazard-intelligence.md) | FR-M08-001 | AC-M08-001 | TC-M08-001 |
| [M08](modules/M08-hazard-intelligence.md) | FR-M08-002 | AC-M08-002 | TC-M08-002 |
| [M08](modules/M08-hazard-intelligence.md) | FR-M08-003 | AC-M08-003 | TC-M08-003 |
| [M08](modules/M08-hazard-intelligence.md) | FR-M08-004 | AC-M08-004 | TC-M08-004 |
| [M08](modules/M08-hazard-intelligence.md) | FR-M08-005 | AC-M08-005 | TC-M08-005 |
| [M08](modules/M08-hazard-intelligence.md) | FR-M08-006 | AC-M08-006 | TC-M08-006 |
| [M09](modules/M09-victim-management.md) | FR-M09-001 | AC-M09-001 | TC-M09-001 |
| [M09](modules/M09-victim-management.md) | FR-M09-002 | AC-M09-002 | TC-M09-002 |
| [M09](modules/M09-victim-management.md) | FR-M09-003 | AC-M09-003 | TC-M09-003 |
| [M09](modules/M09-victim-management.md) | FR-M09-004 | AC-M09-004 | TC-M09-004 |
| [M09](modules/M09-victim-management.md) | FR-M09-005 | AC-M09-005 | TC-M09-005 |
| [M09](modules/M09-victim-management.md) | FR-M09-006 | AC-M09-006 | TC-M09-006 |
| [M10](modules/M10-guidance.md) | FR-M10-001 | AC-M10-001 | TC-M10-001 |
| [M10](modules/M10-guidance.md) | FR-M10-002 | AC-M10-002 | TC-M10-002 |
| [M10](modules/M10-guidance.md) | FR-M10-003 | AC-M10-003 | TC-M10-003 |
| [M10](modules/M10-guidance.md) | FR-M10-004 | AC-M10-004 | TC-M10-004 |
| [M10](modules/M10-guidance.md) | FR-M10-005 | AC-M10-005 | TC-M10-005 |
| [M10](modules/M10-guidance.md) | FR-M10-006 | AC-M10-006 | TC-M10-006 |
| [M11](modules/M11-volunteer-coordination.md) | FR-M11-001 | AC-M11-001 | TC-M11-001 |
| [M11](modules/M11-volunteer-coordination.md) | FR-M11-002 | AC-M11-002 | TC-M11-002 |
| [M11](modules/M11-volunteer-coordination.md) | FR-M11-003 | AC-M11-003 | TC-M11-003 |
| [M11](modules/M11-volunteer-coordination.md) | FR-M11-004 | AC-M11-004 | TC-M11-004 |
| [M11](modules/M11-volunteer-coordination.md) | FR-M11-005 | AC-M11-005 | TC-M11-005 |
| [M11](modules/M11-volunteer-coordination.md) | FR-M11-006 | AC-M11-006 | TC-M11-006 |
| [M11](modules/M11-volunteer-coordination.md) | FR-M11-007 | AC-M11-007 | TC-M11-007 |
| [M12](modules/M12-dispatch-center.md) | FR-M12-001 | AC-M12-001 | TC-M12-001 |
| [M12](modules/M12-dispatch-center.md) | FR-M12-002 | AC-M12-002 | TC-M12-002 |
| [M12](modules/M12-dispatch-center.md) | FR-M12-003 | AC-M12-003 | TC-M12-003 |
| [M12](modules/M12-dispatch-center.md) | FR-M12-004 | AC-M12-004 | TC-M12-004 |
| [M12](modules/M12-dispatch-center.md) | FR-M12-005 | AC-M12-005 | TC-M12-005 |
| [M12](modules/M12-dispatch-center.md) | FR-M12-006 | AC-M12-006 | TC-M12-006 |
| [M12](modules/M12-dispatch-center.md) | FR-M12-007 | AC-M12-007 | TC-M12-007 |
| [M12](modules/M12-dispatch-center.md) | FR-M12-008 | AC-M12-008 | TC-M12-008 |
| [M13](modules/M13-resource-coordination.md) | FR-M13-001 | AC-M13-001 | TC-M13-001 |
| [M13](modules/M13-resource-coordination.md) | FR-M13-002 | AC-M13-002 | TC-M13-002 |
| [M13](modules/M13-resource-coordination.md) | FR-M13-003 | AC-M13-003 | TC-M13-003 |
| [M13](modules/M13-resource-coordination.md) | FR-M13-004 | AC-M13-004 | TC-M13-004 |
| [M13](modules/M13-resource-coordination.md) | FR-M13-005 | AC-M13-005 | TC-M13-005 |
| [M13](modules/M13-resource-coordination.md) | FR-M13-006 | AC-M13-006 | TC-M13-006 |
| [M13](modules/M13-resource-coordination.md) | FR-M13-007 | AC-M13-007 | TC-M13-007 |
| [M14](modules/M14-hospital-readiness.md) | FR-M14-001 | AC-M14-001 | TC-M14-001 |
| [M14](modules/M14-hospital-readiness.md) | FR-M14-002 | AC-M14-002 | TC-M14-002 |
| [M14](modules/M14-hospital-readiness.md) | FR-M14-003 | AC-M14-003 | TC-M14-003 |
| [M14](modules/M14-hospital-readiness.md) | FR-M14-004 | AC-M14-004 | TC-M14-004 |
| [M14](modules/M14-hospital-readiness.md) | FR-M14-005 | AC-M14-005 | TC-M14-005 |
| [M14](modules/M14-hospital-readiness.md) | FR-M14-006 | AC-M14-006 | TC-M14-006 |
| [M14](modules/M14-hospital-readiness.md) | FR-M14-007 | AC-M14-007 | TC-M14-007 |
| [M15](modules/M15-hospital-handover.md) | FR-M15-001 | AC-M15-001 | TC-M15-001 |
| [M15](modules/M15-hospital-handover.md) | FR-M15-002 | AC-M15-002 | TC-M15-002 |
| [M15](modules/M15-hospital-handover.md) | FR-M15-003 | AC-M15-003 | TC-M15-003 |
| [M15](modules/M15-hospital-handover.md) | FR-M15-004 | AC-M15-004 | TC-M15-004 |
| [M15](modules/M15-hospital-handover.md) | FR-M15-005 | AC-M15-005 | TC-M15-005 |
| [M15](modules/M15-hospital-handover.md) | FR-M15-006 | AC-M15-006 | TC-M15-006 |
| [M15](modules/M15-hospital-handover.md) | FR-M15-007 | AC-M15-007 | TC-M15-007 |
| [M16](modules/M16-communications.md) | FR-M16-001 | AC-M16-001 | TC-M16-001 |
| [M16](modules/M16-communications.md) | FR-M16-002 | AC-M16-002 | TC-M16-002 |
| [M16](modules/M16-communications.md) | FR-M16-003 | AC-M16-003 | TC-M16-003 |
| [M16](modules/M16-communications.md) | FR-M16-004 | AC-M16-004 | TC-M16-004 |
| [M16](modules/M16-communications.md) | FR-M16-005 | AC-M16-005 | TC-M16-005 |
| [M16](modules/M16-communications.md) | FR-M16-006 | AC-M16-006 | TC-M16-006 |
| [M16](modules/M16-communications.md) | FR-M16-007 | AC-M16-007 | TC-M16-007 |
| [M17](modules/M17-integration-adapters.md) | FR-M17-001 | AC-M17-001 | TC-M17-001 |
| [M17](modules/M17-integration-adapters.md) | FR-M17-002 | AC-M17-002 | TC-M17-002 |
| [M17](modules/M17-integration-adapters.md) | FR-M17-003 | AC-M17-003 | TC-M17-003 |
| [M17](modules/M17-integration-adapters.md) | FR-M17-004 | AC-M17-004 | TC-M17-004 |
| [M17](modules/M17-integration-adapters.md) | FR-M17-005 | AC-M17-005 | TC-M17-005 |
| [M17](modules/M17-integration-adapters.md) | FR-M17-006 | AC-M17-006 | TC-M17-006 |
| [M17](modules/M17-integration-adapters.md) | FR-M17-007 | AC-M17-007 | TC-M17-007 |
| [M18](modules/M18-analytics.md) | FR-M18-001 | AC-M18-001 | TC-M18-001 |
| [M18](modules/M18-analytics.md) | FR-M18-002 | AC-M18-002 | TC-M18-002 |
| [M18](modules/M18-analytics.md) | FR-M18-003 | AC-M18-003 | TC-M18-003 |
| [M18](modules/M18-analytics.md) | FR-M18-004 | AC-M18-004 | TC-M18-004 |
| [M18](modules/M18-analytics.md) | FR-M18-005 | AC-M18-005 | TC-M18-005 |
| [M18](modules/M18-analytics.md) | FR-M18-006 | AC-M18-006 | TC-M18-006 |
| [M18](modules/M18-analytics.md) | FR-M18-007 | AC-M18-007 | TC-M18-007 |
| [M19](modules/M19-workflow-simulator.md) | FR-M19-001 | AC-M19-001 | TC-M19-001 |
| [M19](modules/M19-workflow-simulator.md) | FR-M19-002 | AC-M19-002 | TC-M19-002 |
| [M19](modules/M19-workflow-simulator.md) | FR-M19-003 | AC-M19-003 | TC-M19-003 |
| [M19](modules/M19-workflow-simulator.md) | FR-M19-004 | AC-M19-004 | TC-M19-004 |
| [M19](modules/M19-workflow-simulator.md) | FR-M19-005 | AC-M19-005 | TC-M19-005 |
| [M19](modules/M19-workflow-simulator.md) | FR-M19-006 | AC-M19-006 | TC-M19-006 |
| [M19](modules/M19-workflow-simulator.md) | FR-M19-007 | AC-M19-007 | TC-M19-007 |
| [M19](modules/M19-workflow-simulator.md) | FR-M19-008 | AC-M19-008 | TC-M19-008 |
| [M19](modules/M19-workflow-simulator.md) | FR-M19-009 | AC-M19-009 | TC-M19-009 |
| [M19](modules/M19-workflow-simulator.md) | FR-M19-010 | AC-M19-010 | TC-M19-010 |

## Step 2.4.3 — database proposal

The linked [database tests](database/DATABASE_TEST_SPECIFICATIONS.md) give constraint references and expected outcomes.

| Database case | Existing requirement | Entities |
|---|---|---|
| DB-TC-001 | FR-M00-008 | outbox_events |
| DB-TC-002 | FR-M01-001 | users |
| DB-TC-003 | FR-M01-003 | organizations |
| DB-TC-004 | FR-M01-004 | memberships |
| DB-TC-005 | FR-M02-002 | audit_events |
| DB-TC-006 | FR-M02-001 | security_events |
| DB-TC-007 | FR-M03-006 | reports |
| DB-TC-008 | FR-M03-009 | report_addenda |
| DB-TC-009 | FR-M03-008 | attachments |
| DB-TC-010 | FR-M04-002 | location_observations |
| DB-TC-011 | FR-M04-006 | location_resolutions |
| DB-TC-012 | FR-M05-005 | idempotency_records |
| DB-TC-013 | FR-M06-006 | ai_jobs |
| DB-TC-014 | FR-M06-005 | ai_suggestions |
| DB-TC-015 | FR-M07-001 | incidents |
| DB-TC-016 | FR-M07-003 | incident_reports |
| DB-TC-017 | FR-M07-002 | match_candidates |
| DB-TC-018 | FR-M07-007 | incident_events |
| DB-TC-019 | FR-M08-001 | hazard_observations |
| DB-TC-020 | FR-M09-001 | victims |
| DB-TC-021 | FR-M09-002 | victim_observations |
| DB-TC-022 | FR-M10-001 | guidance_articles |
| DB-TC-023 | FR-M10-003 | guidance_versions |
| DB-TC-024 | FR-M11-003 | volunteer_profiles |
| DB-TC-025 | FR-M11-002 | qualifications |
| DB-TC-026 | FR-M11-005 | volunteer_tasks |
| DB-TC-027 | FR-M12-008 | dispatch_decisions |
| DB-TC-028 | FR-M13-002 | resources |
| DB-TC-029 | FR-M13-007 | resource_status_events |
| DB-TC-030 | FR-M13-006 | assignments |
| DB-TC-031 | FR-M14-001 | hospitals |
| DB-TC-032 | FR-M14-002 | hospital_capabilities |
| DB-TC-033 | FR-M14-004 | readiness_snapshots |
| DB-TC-034 | FR-M15-001 | handovers |
| DB-TC-035 | FR-M15-005 | handover_versions |
| DB-TC-036 | FR-M15-006 | handover_acknowledgements |
| DB-TC-037 | FR-M16-001 | messages |
| DB-TC-038 | FR-M16-003 | delivery_attempts |
| DB-TC-039 | FR-M16-004 | message_acknowledgements |
| DB-TC-040 | FR-M17-004 | integration_configs |
| DB-TC-041 | FR-M17-005 | external_references |
| DB-TC-042 | FR-M17-006 | integration_attempts |
| DB-TC-043 | FR-M19-002 | simulation_runs |
| DB-TC-044 | FR-M19-001 | scenario_definitions |
| DB-TC-045 | FR-M19-009 | simulation_results |
| DB-TC-046 | FR-M03-010 | report_receipts |
| DB-TC-047 | FR-M00-008 | consumer_receipts |
| DB-TC-048 | FR-M03-006 | reports |
| DB-TC-049 | FR-M03-006 | reports, idempotency_records |
| DB-TC-050 | FR-M03-004 | reports, location_observations, location_resolutions |
| DB-TC-051 | FR-M03-009 | reports, report_addenda |
| DB-TC-052 | FR-M03-010 | report_receipts, reports |
| DB-TC-053 | FR-M07-003 | incident_reports, incident_events |
| DB-TC-054 | FR-M07-005 | incident_reports, incidents |
| DB-TC-055 | FR-M13-006 | assignments, resources, resource_status_events |
| DB-TC-056 | FR-M13-005 | assignments |
| DB-TC-057 | FR-M15-005 | handover_versions, handovers |
| DB-TC-058 | FR-M15-006 | handover_acknowledgements, handover_versions |
| DB-TC-059 | FR-M01-004 | memberships, reports |
| DB-TC-060 | FR-M02-002 | audit_events, security_events |
| DB-TC-061 | FR-M00-008 | outbox_events, reports |
| DB-TC-062 | FR-M00-008 | consumer_receipts, outbox_events |
| DB-TC-063 | FR-M00-004 | users, organizations |
| DB-TC-064 | FR-M19-002 | simulation_runs, simulation_results |
| DB-TC-065 | FR-M03-010 | report_receipts, report_addenda |
| DB-TC-066 | FR-M14-004 | readiness_snapshots |
| DB-TC-067 | FR-M06-005 | ai_suggestions, incidents |
| DB-TC-068 | FR-M16-004 | messages, message_acknowledgements |
| DB-TC-069 | FR-M05-007 | idempotency_records, reports |
| DB-TC-070 | FR-M07-006 | incidents |
| DB-TC-071 | FR-M00-009 | simulation_runs, outbox_events |
| DB-TC-072 | FR-M18-001 | incident_reports, assignments |

## Steps 2.4.4–2.4.6

[API operation and test mappings](api/API_TESTS.md), [security case mappings](security/SECURITY_TESTS.md) and [synthetic scenarios](testing/SCENARIOS.md) extend the existing IDs.

API-TC-015, API-TC-016, API-TC-017, SEC-TC-010, DB-TC-048 and DB-TC-052 cover FR-M03-006, FR-M03-010 and FR-M05-007. Lose the initial response, replay the same UUID, payload and proof, and assert one report plus the existing receipt. Wrong or absent proof reveals no state. After rotation the old proof fails. API-TC-070, API-TC-073 and DB-TC-058 cover FR-M15-006 and enforce exact facility, intended recipient, version and tenant. Tests are NOT EXECUTED.

The [operation acceptance assertions](api/API_TESTS.md#operation-acceptance-assertions) retain all 88 API operation/test mappings and exercise permission and response gates per operation. SC-11 adds no requirement or test identifier. Existing hospital handover denial cases exercise missing facility grant, inactive membership and incorrect coordinator role separately. All cases NOT EXECUTED.

DB-TC-073 extends FR-M14-005 / AC-M14-005 / TC-M14-005 and API-TC-070 / API-TC-073 with grant issuance, concurrency, revocation and fail-closed cases. NOT EXECUTED.

API-064/API-TC-064 verify organization-admin provisioning against FR-M14-001 / AC-M14-001. API-089/API-TC-089 and API-090/API-TC-090 map to FR-M14-005 / AC-M14-005 and complement DB-TC-073. API-TC-070 verifies facility and recipient-scoped reads. API-TC-073 additionally verifies current version and intended delivered recipient. All NOT EXECUTED.

## M00 execution evidence

[Observed M00 results](deployment/M00_ACCEPTANCE.md) map TC-M00-001 through TC-M00-010 to their existing FR and AC identifiers. TC-M00-006 has passing clean and restored hosted CI runs and a hosted Ruff failure for the isolated lint violation. TC-M00-007 verifies client-triggered validation and redacted request correlation. TC-M00-008 verifies durable visibility after commit and absence after rollback from a fresh database connection.

### D04 M01 amendment

| Decision | Requirements | Acceptance cases | Evidence |
|---|---|---|---|
| Idle and absolute session limits | FR-M01-002, FR-M01-007 | TC-M01-002, TC-M01-007 | Backend expiry and browser fixture passed |
| Audited platform grants and atomic bootstrap | FR-M01-003, FR-M01-004 | TC-M01-003, TC-M01-004 | API, PostgreSQL operator and live browser checks passed. |
| Exclusive account status and last administrator protection | FR-M01-004, FR-M01-005 | TC-M01-004, TC-M01-005 | API and PostgreSQL concurrency checks passed. |

| SC-13 protected grant and enrollment provenance | FR-M01-003, FR-M01-004 | TC-M01-003, TC-M01-004, DB-TC-004 | PostgreSQL privilege, provenance and rollback checks passed |

### M02 runtime verification

| Requirements | Evidence |
|---|---|
| FR-M02-001, FR-M02-006 | TC-M02-001/006, DB-TC-006 and redacted denial response and outage checks |
| FR-M02-002, FR-M02-003 | TC-M02-002/003, DB-TC-005/060 and transactional M01 evidence and replay checks |
| FR-M02-004, FR-M02-005, FR-M02-008 | TC-M02-004/005/008 and SC-14 body, shared counter, proxy and configuration checks |
| FR-M02-007 | TC-M02-007, API-TC-013/014 and live auditor history checks |

See the [M02 acceptance report](deployment/M02_ACCEPTANCE.md).

The [M12 verification record](deployment/M12_ACCEPTANCE.md#traceability) maps
TC-M12-001 through TC-M12-008, API-TC-054 through API-TC-057, and DB-TC-027
to executable API, PostGIS and HTTPS browser checks.

The [M16 verification record](deployment/M16_ACCEPTANCE.md#acceptance-evidence)
maps TC-M16-001 through TC-M16-007, API-TC-075 through API-TC-078, and
DB-TC-037 through DB-TC-039 to API, outbox, PostGIS and browser checks.

The [M13 verification record](deployment/M13_ACCEPTANCE.md#acceptance-evidence)
maps TC-M13-001 through TC-M13-007, API-TC-058 through API-TC-063,
API-TC-091, and DB-TC-028 through DB-TC-030 to executable evidence.

## Stage 3 cumulative verification

The [Stage 3 acceptance record](deployment/STAGE3_ACCEPTANCE.md) tracks the
cross-module scenario, profile wiring and clean-install and upgrade evidence.
Individual module records retain their existing requirement and test-case
mappings.
