# Module registry

**DRAFT — PENDING ARCHITECTURE APPROVAL**

IDs are permanent. The table lists direct implementation prerequisites. Optional integrations do not constrain implementation order.

| ID | Responsibility | Required first |
|---|---|---|
| M00 | Project infrastructure | None |
| M01 | Identity and access management | M00 |
| M02 | Emergency cybersecurity and auditing | M00, M01 |
| M03 | Smart witness reporting | M00, M02 |
| M04 | Road-location resolution | M03 |
| M05 | Offline synchronization | M03, M04 |
| M06 | Multilingual voice and AI assistance | M03, M05 |
| M07 | Incident intelligence and reconciliation | M03, M04 |
| M08 | Scene hazard intelligence | M07 |
| M09 | Multi-victim management | M07 |
| M10 | General first-response guidance using approved static content | M00, M02 |
| M11 | Verified volunteer coordination using simulated tasks | M01, M07, M12, M16 |
| M12 | Dispatcher command center | M01, M02, M07 |
| M13 | Emergency resource coordination | M12 |
| M14 | Hospital readiness | M01, M12 |
| M15 | Structured hospital handover | M09, M13, M14, M16 |
| M16 | Emergency communications | M01, M02, M07 |
| M17 | External integration adapters | M04, M13, M14, M16 |
| M18 | Road accident analytics | M07, M12, M15, M16 |
| M19 | Emergency workflow simulator | All preceding modules required by its approved simulation scenarios |

## Proposed implementation order

M00 → M01 → M02 → M03 → M04 → M05 → M07 → M08 → M09 → M10 → M12 → M16 → M13 → M14 → M15 → M06 → M11 → M17 → M18 → M19.

Module identifiers are permanent and must not be renumbered to match implementation order.

## Integration boundaries

- M08 can later use optional M06 enhancements. Its only mandatory prerequisite is M07.
- M19 requires the preceding modules used by each approved scenario. No fixed scenario list is supplied.
- M00 owns the shared transactional outbox. M16 owns emergency communication workflows.
- M03 witness originals must survive M07 reconciliation. M05 retries reuse the client report UUID.
- M10 uses approved static content. M06 assistance remains optional. M11 tasks are simulated.
- M17 must keep external dispatch disabled. Simulation isolation applies before M19 as well as during scenario execution.

## Module engineering specifications

The following proposals require approval. M19 full-system runs would require M00–M18. Partial scenarios keep their approved prerequisites. Neither case postpones M00 safeguards.

| Specification | Proposed ownership | Boundary |
|---|---|---|
| [M00](modules/M00-infrastructure.md) | outbox_events, consumer_receipts | Shared infrastructure only. M16 handles communication |
| [M01](modules/M01-identity.md) | users, organizations, memberships | Access decisions only. M02 retains audit events |
| [M02](modules/M02-security-audit.md) | audit_events, security_events | M01 determines identity and membership |
| [M03](modules/M03-witness-reporting.md) | reports, report_addenda, attachments, report_receipts | M07 links, M04 resolves locations and M08 reviews hazards |
| [M04](modules/M04-location-resolution.md) | location_observations, location_resolutions | M03 retains original location evidence |
| [M05](modules/M05-offline-sync.md) | idempotency_records. Client synchronization records reside separately in IndexedDB. | M03 owns report creation and receipt |
| [M06](modules/M06-ai-assistance.md) | ai_jobs, ai_suggestions | No writes to incident or coordination decisions |
| [M07](modules/M07-incident-reconciliation.md) | incidents, incident_reports, match_candidates, incident_events | UIR identity only. Constituent records stay with owners |
| [M08](modules/M08-hazard-intelligence.md) | hazard_observations | M03 retains raw witness observations |
| [M09](modules/M09-victim-management.md) | victims, victim_observations | M15 owns handover versions |
| [M10](modules/M10-guidance.md) | guidance_articles, guidance_versions | Static approved material only |
| [M11](modules/M11-volunteer-coordination.md) | volunteer_profiles, qualifications, volunteer_tasks | M16 simulates delivery. M01 owns accounts |
| [M12](modules/M12-dispatch-center.md) | dispatch_decisions | No writes to downstream domains |
| [M13](modules/M13-resource-coordination.md) | resources, resource_status_events, assignments | M12 retains decision rationale |
| [M14](modules/M14-hospital-readiness.md) | hospitals, hospital_capabilities, readiness_snapshots, hospital_access_grants | Readiness does not select a facility |
| [M15](modules/M15-hospital-handover.md) | handovers, handover_versions, handover_acknowledgements | M16 owns transport. M15 owns handover acknowledgement |
| [M16](modules/M16-communications.md) | messages, delivery_attempts, message_acknowledgements | M00 owns the outbox |
| [M17](modules/M17-integration-adapters.md) | integration_configs, external_references, integration_attempts | Mock adapters only |
| [M18](modules/M18-analytics.md) | None. Read-only | Read-only aggregation |
| [M19](modules/M19-workflow-simulator.md) | simulation_runs, scenario_definitions, simulation_results | M00 enforces isolation from startup |


E46 report_receipts (M03) and E47 consumer_receipts (M00) are [owner-approved additions](database/SCHEMA_CHANGE_REGISTER.md).

E48 hospital_access_grants is owner-approved and owned by M14.
