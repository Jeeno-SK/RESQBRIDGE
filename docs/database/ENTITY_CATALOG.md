# Application entity catalog

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

The first 45 IDs preserve baseline inventory order. E46, E47 and E48 are owner-approved. The 48 entries describe the application table design before migrations. Phase follows the implementation order. Related modules reflect FK neighbors, supplemented by M18 read-only selectors and M19 scenario calls. The requirement is the primary design anchor. For all other requirements see [module coverage](../TRACEABILITY_MATRIX.md).

Memberships, incident_reports and consumer_receipts are explicit association records included once. No implicit domain join tables. Proposed framework baseline with contenttypes, auth, migrations and database sessions, without admin or PermissionsMixin on the custom account, estimates six framework tables — django_migrations, django_content_type, auth_permission, auth_group, auth_group_permissions and django_session. The group-permission join is included in six. Confirm installed apps and actual counts in M00. Do not create auth_user. No materialized analytics or database views proposed. Five client stores are catalogued separately. File bytes, generated OpenAPI types, mock payloads, readiness freshness and analytics are external or derived, never extra application tables.


| ID | Logical | Table | Owner | Business purpose | FR | Related | Class | Persistence and lifecycle | Phase |
|---|---|---|---|---|---|---|---|---|---|
| E01 | Outbox Events | outbox_events | M00 | Relay a committed domain change | FR-M00-008 | M16 | I | durable · pending | 1 |
| E02 | Users | users | M01 | Authenticate a synthetic account | FR-M01-001 | M02, M03, M04, M06, M07, M08, M09, M10, M11, M12, M13, M14, M15, M16, M19 | R | durable · recorded | 2 |
| E03 | Organizations | organizations | M01 | Define an access boundary | FR-M01-003 | M02, M03, M04, M05, M06, M07, M08, M09, M11, M12, M13, M14, M15, M16, M17, M19 | C | durable · active | 2 |
| E04 | Memberships | memberships | M01 | Bind an account to one scoped role | FR-M01-004 | M16 | C | durable · pending | 2 |
| E05 | Audit Events | audit_events | M02 | Attribute business changes | FR-M02-002 | M01 | C | durable · recorded | 3 |
| E06 | Security Events | security_events | M02 | Record security decisions including anonymous denials | FR-M02-001 | M01 | C | durable · recorded | 3 |
| E07 | Reports | reports | M03 | Preserve the original witness account | FR-M03-006 | M01, M04, M05, M06, M07, M08 | R | durable · recorded | 4 |
| E08 | Report Addenda | report_addenda | M03 | Append a correction without replacing intake | FR-M03-009 | M01 | R | durable · recorded | 4 |
| E09 | Attachments | attachments | M03 | Describe private synthetic report artifacts | FR-M03-008 | M01, M06 | R | durable · recorded | 4 |
| E10 | Location Observations | location_observations | M04 | Normalize evidence while retaining its source | FR-M04-002 | M01, M03 | R | durable · recorded | 5 |
| E11 | Location Resolutions | location_resolutions | M04 | Version a reviewed interpretation of evidence | FR-M04-006 | M01, M07 | R | durable · recorded | 5 |
| E12 | Idempotency Records | idempotency_records | M05 | Coordinate replay of an authorized request | FR-M05-005 | M01, M03 | C | durable · processing | 6 |
| E13 | Ai Jobs | ai_jobs | M06 | Track optional processing against source evidence | FR-M06-006 | M01, M03 | R | durable · queued | 16 |
| E14 | Ai Suggestions | ai_suggestions | M06 | Separate reviewable output from incident truth | FR-M06-005 | M01 | R | durable · pending | 16 |
| E15 | Incidents | incidents | M07 | Anchor the UIR and current coordination lifecycle | FR-M07-001 | M01, M04, M08, M09, M11, M12, M16 | C | durable · new | 7 |
| E16 | Incident Reports | incident_reports | M07 | Keep one historical association per reviewed link period | FR-M07-003 | M01, M03 | C | durable · recorded | 7 |
| E17 | Match Candidates | match_candidates | M07 | Explain a potential report association | FR-M07-002 | M01, M03 | C | durable · pending | 7 |
| E18 | Incident Events | incident_events | M07 | Order incident history and preserve review rationale | FR-M07-007 | M01 | C | durable · recorded | 7 |
| E19 | Hazard Observations | hazard_observations | M08 | Preserve independent and conflicting scene evidence | FR-M08-001 | M01, M03, M07 | R | durable · reported | 8 |
| E20 | Victims | victims | M09 | Distinguish synthetic subjects in an incident | FR-M09-001 | M01, M07, M15 | R | durable · recorded | 9 |
| E21 | Victim Observations | victim_observations | M09 | Append non-diagnostic observations | FR-M09-002 | M01, M15 | R | durable · recorded | 9 |
| E22 | Guidance Articles | guidance_articles | M10 | Identify approved static topics | FR-M10-001 | — | I | durable · recorded | 10 |
| E23 | Guidance Versions | guidance_versions | M10 | Preserve bilingual publication decisions | FR-M10-003 | M01 | P | durable · draft | 10 |
| E24 | Volunteer Profiles | volunteer_profiles | M11 | Manage eligibility of simulated adults | FR-M11-003 | M01 | R | durable · pending | 17 |
| E25 | Qualifications | qualifications | M11 | Retain synthetic verification evidence | FR-M11-002 | M01 | R | durable · recorded | 17 |
| E26 | Volunteer Tasks | volunteer_tasks | M11 | Record a simulated volunteer task | FR-M11-005 | M01, M07, M12, M16 | C | durable · assigned | 17 |
| E27 | Dispatch Decisions | dispatch_decisions | M12 | Record human coordination intent | FR-M12-008 | M01, M07, M11, M13 | C | durable · recorded | 11 |
| E28 | Resources | resources | M13 | Register synthetic units and operational availability | FR-M13-002 | M01, M17 | I | durable · available | 13 |
| E29 | Resource Status Events | resource_status_events | M13 | Record resource and assignment transitions | FR-M13-007 | M01 | C | durable · recorded | 13 |
| E30 | Assignments | assignments | M13 | Serialize human-authorized simulated reservations | FR-M13-006 | M01, M12, M15 | C | durable · proposed | 13 |
| E31 | Hospitals | hospitals | M14 | Register a synthetic facility | FR-M14-001 | M01, M15, M17 | I | durable · recorded | 14 |
| E32 | Hospital Capabilities | hospital_capabilities | M14 | Describe a facility capability | FR-M14-002 | M01 | I | durable · recorded | 14 |
| E33 | Readiness Snapshots | readiness_snapshots | M14 | Append attributable simulated capacity observations | FR-M14-004 | M01 | C | durable · recorded | 14 |
| E34 | Handovers | handovers | M15 | Scope a synthetic transfer to one victim and recipient | FR-M15-001 | M01, M09, M13, M14 | R | durable · draft | 15 |
| E35 | Handover Versions | handover_versions | M15 | Retain structured version evidence | FR-M15-005 | M01, M09, M16 | R | durable · recorded | 15 |
| E36 | Handover Acknowledgements | handover_acknowledgements | M15 | Confirm a specific delivered version | FR-M15-006 | M01 | R | durable · recorded | 15 |
| E37 | Messages | messages | M16 | Track internal simulated delivery | FR-M16-001 | M00, M01, M07, M11, M15 | C | durable · queued | 12 |
| E38 | Delivery Attempts | delivery_attempts | M16 | Record each simulated transport outcome | FR-M16-003 | M01 | C | durable · recorded | 12 |
| E39 | Message Acknowledgements | message_acknowledgements | M16 | Record human message acknowledgement | FR-M16-004 | M01 | C | durable · recorded | 12 |
| E40 | Integration Configs | integration_configs | M17 | Identify approved mock interfaces | FR-M17-004 | M01 | I | durable · recorded | 18 |
| E41 | External References | external_references | M17 | Correlate mock identifiers to approved resources or hospitals | FR-M17-005 | M01, M13, M14 | C | durable · recorded | 18 |
| E42 | Integration Attempts | integration_attempts | M17 | Record mock validation and timeout outcomes | FR-M17-006 | M01 | I | durable · recorded | 18 |
| E43 | Simulation Runs | simulation_runs | M19 | Execute reproducible isolated scenarios | FR-M19-002 | M01 | S | durable · planned | 20 |
| E44 | Scenario Definitions | scenario_definitions | M19 | Version synthetic scenario recipes | FR-M19-001 | M01 | S | durable · recorded | 20 |
| E45 | Simulation Results | simulation_results | M19 | Compare expected and actual synthetic checkpoints | FR-M19-009 | M01 | S | durable · recorded | 20 |
| E46 | Report Receipts | report_receipts | M03 | Control receipt access separately from witness evidence | FR-M03-010 | M01 | R | durable · recorded | 4 |
| E47 | Consumer Receipts | consumer_receipts | M00 | Deduplicate each local consumer effect | FR-M00-008 | — | I | durable · recorded | 1 |

| E48 | Hospital Access Grants | hospital_access_grants | M14 | Explicit scoped facility authorization | FR-M14-005 | M01 | C | durable grant and revocation history | 14 |
