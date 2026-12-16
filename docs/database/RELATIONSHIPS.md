# Foreign key register

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

Cardinality reads from one parent to children. Each child refers to one parent unless optional, then zero or one. Conditional uniqueness limits active links separately. Every FK requires an existing UUID target and a scoped lookup inside the transaction. Check all tenant-bearing parents against the child’s server-assigned organization. Global accounts require an authorized active membership for scoped actions. Historical actor references survive deactivation. Scope-less M02 rows require explicit platform authority. Compare M00 logical scope with the originating tenant on consumption.

Use Django PROTECT for every listed reference to preserve provenance even during grouped ORM deletions. PostgreSQL NO ACTION is a distinct database FK policy, checked no later than commit. RESTRICT can permit an ORM collector path inappropriate for history. CASCADE risks losing evidence and SET_NULL erases attribution. Nullable links model absence at insertion, not erasure. No automatic tenant or user purge.

Outbox aggregate and scope, audit targets and optional provider references are typed logical evidence, not generic write handles or enforced FKs. Validate owner and object through a selector at creation. Avoid backward dependencies. M07 references M04 resolutions through incidents. M04 never writes incidents. The UIR joins linked reports, source observations, hazards, victims, decisions, assignments via decisions, handovers via victims and messages via incident. Preserve originating links in history after reversal. Human and organization checks also apply to indirect paths.


| ID | Source | Column | Target | Parent to children | Optional | Owner | ORM and DB | Tenant rule |
|---|---|---|---|---|---|---|---|---|
| R001 | memberships | org_id | organizations.id | 0..many | False | M01 | PROTECT / NO ACTION | tenant root |
| R002 | memberships | user_id | users.id | 0..many | False | M01 | PROTECT / NO ACTION | membership check |
| R003 | audit_events | org_id | organizations.id | 0..many | True | M02 | PROTECT / NO ACTION | tenant root |
| R004 | audit_events | actor_id | users.id | 0..many | True | M02 | PROTECT / NO ACTION | membership check |
| R005 | security_events | org_id | organizations.id | 0..many | True | M02 | PROTECT / NO ACTION | tenant root |
| R006 | security_events | actor_id | users.id | 0..many | True | M02 | PROTECT / NO ACTION | membership check |
| R007 | reports | org_id | organizations.id | 0..many | False | M03 | PROTECT / NO ACTION | tenant root |
| R008 | reports | reporter_id | users.id | 0..many | True | M03 | PROTECT / NO ACTION | membership check |
| R009 | report_addenda | org_id | organizations.id | 0..many | False | M03 | PROTECT / NO ACTION | tenant root |
| R010 | report_addenda | report_id | reports.id | 0..many | False | M03 | PROTECT / NO ACTION | same tenant or global parent |
| R011 | report_addenda | author_id | users.id | 0..many | True | M03 | PROTECT / NO ACTION | membership check |
| R012 | report_addenda | receipt_id | report_receipts.id | 0..many | True | M03 | PROTECT / NO ACTION | same tenant or global parent |
| R013 | attachments | org_id | organizations.id | 0..many | False | M03 | PROTECT / NO ACTION | tenant root |
| R014 | attachments | report_id | reports.id | 0..many | False | M03 | PROTECT / NO ACTION | same tenant or global parent |
| R015 | location_observations | org_id | organizations.id | 0..many | False | M04 | PROTECT / NO ACTION | tenant root |
| R016 | location_observations | report_id | reports.id | 0..many | False | M04 | PROTECT / NO ACTION | same tenant or global parent |
| R017 | location_observations | recorded_by | users.id | 0..many | True | M04 | PROTECT / NO ACTION | membership check |
| R018 | location_resolutions | org_id | organizations.id | 0..many | False | M04 | PROTECT / NO ACTION | tenant root |
| R019 | location_resolutions | observation_id | location_observations.id | 0..many | False | M04 | PROTECT / NO ACTION | same tenant or global parent |
| R020 | location_resolutions | reviewer_id | users.id | 0..many | False | M04 | PROTECT / NO ACTION | membership check |
| R021 | idempotency_records | org_id | organizations.id | 0..many | False | M05 | PROTECT / NO ACTION | tenant root |
| R022 | idempotency_records | result_id | reports.id | 0..many | True | M05 | PROTECT / NO ACTION | same tenant or global parent |
| R023 | ai_jobs | org_id | organizations.id | 0..many | False | M06 | PROTECT / NO ACTION | tenant root |
| R024 | ai_jobs | report_id | reports.id | 0..many | False | M06 | PROTECT / NO ACTION | same tenant or global parent |
| R025 | ai_jobs | attachment_id | attachments.id | 0..many | True | M06 | PROTECT / NO ACTION | same tenant or global parent |
| R026 | ai_suggestions | org_id | organizations.id | 0..many | False | M06 | PROTECT / NO ACTION | tenant root |
| R027 | ai_suggestions | job_id | ai_jobs.id | 0..many | False | M06 | PROTECT / NO ACTION | same tenant or global parent |
| R028 | ai_suggestions | reviewer_id | users.id | 0..many | True | M06 | PROTECT / NO ACTION | membership check |
| R029 | incidents | org_id | organizations.id | 0..many | False | M07 | PROTECT / NO ACTION | tenant root |
| R030 | incidents | opened_by | users.id | 0..many | False | M07 | PROTECT / NO ACTION | membership check |
| R031 | incidents | resolution_id | location_resolutions.id | 0..many | True | M07 | PROTECT / NO ACTION | same tenant or global parent |
| R032 | incident_reports | org_id | organizations.id | 0..many | False | M07 | PROTECT / NO ACTION | tenant root |
| R033 | incident_reports | incident_id | incidents.id | 0..many | False | M07 | PROTECT / NO ACTION | same tenant or global parent |
| R034 | incident_reports | report_id | reports.id | 0..many | False | M07 | PROTECT / NO ACTION | same tenant or global parent |
| R035 | incident_reports | linked_by | users.id | 0..many | False | M07 | PROTECT / NO ACTION | membership check |
| R036 | incident_reports | unlinked_by | users.id | 0..many | True | M07 | PROTECT / NO ACTION | membership check |
| R037 | match_candidates | org_id | organizations.id | 0..many | False | M07 | PROTECT / NO ACTION | tenant root |
| R038 | match_candidates | report_id | reports.id | 0..many | False | M07 | PROTECT / NO ACTION | same tenant or global parent |
| R039 | match_candidates | incident_id | incidents.id | 0..many | False | M07 | PROTECT / NO ACTION | same tenant or global parent |
| R040 | match_candidates | reviewer_id | users.id | 0..many | True | M07 | PROTECT / NO ACTION | membership check |
| R041 | incident_events | org_id | organizations.id | 0..many | False | M07 | PROTECT / NO ACTION | tenant root |
| R042 | incident_events | incident_id | incidents.id | 0..many | False | M07 | PROTECT / NO ACTION | same tenant or global parent |
| R043 | incident_events | actor_id | users.id | 0..many | False | M07 | PROTECT / NO ACTION | membership check |
| R044 | incident_events | link_id | incident_reports.id | 0..many | True | M07 | PROTECT / NO ACTION | same tenant or global parent |
| R045 | hazard_observations | org_id | organizations.id | 0..many | False | M08 | PROTECT / NO ACTION | tenant root |
| R046 | hazard_observations | incident_id | incidents.id | 0..many | False | M08 | PROTECT / NO ACTION | same tenant or global parent |
| R047 | hazard_observations | report_id | reports.id | 0..many | True | M08 | PROTECT / NO ACTION | same tenant or global parent |
| R048 | hazard_observations | supersedes_id | hazard_observations.id | 0..many | True | M08 | PROTECT / NO ACTION | same tenant or global parent |
| R049 | hazard_observations | reviewer_id | users.id | 0..many | True | M08 | PROTECT / NO ACTION | membership check |
| R050 | victims | org_id | organizations.id | 0..many | False | M09 | PROTECT / NO ACTION | tenant root |
| R051 | victims | incident_id | incidents.id | 0..many | False | M09 | PROTECT / NO ACTION | same tenant or global parent |
| R052 | victim_observations | org_id | organizations.id | 0..many | False | M09 | PROTECT / NO ACTION | tenant root |
| R053 | victim_observations | victim_id | victims.id | 0..many | False | M09 | PROTECT / NO ACTION | same tenant or global parent |
| R054 | victim_observations | observer_id | users.id | 0..many | False | M09 | PROTECT / NO ACTION | membership check |
| R055 | guidance_versions | article_id | guidance_articles.id | 0..many | False | M10 | PROTECT / NO ACTION | same tenant or global parent |
| R056 | guidance_versions | approved_by | users.id | 0..many | True | M10 | PROTECT / NO ACTION | membership check |
| R057 | volunteer_profiles | org_id | organizations.id | 0..many | False | M11 | PROTECT / NO ACTION | tenant root |
| R058 | volunteer_profiles | user_id | users.id | 0..many | False | M11 | PROTECT / NO ACTION | membership check |
| R059 | volunteer_profiles | reviewer_id | users.id | 0..many | True | M11 | PROTECT / NO ACTION | membership check |
| R060 | qualifications | org_id | organizations.id | 0..many | False | M11 | PROTECT / NO ACTION | tenant root |
| R061 | qualifications | profile_id | volunteer_profiles.id | 0..many | False | M11 | PROTECT / NO ACTION | same tenant or global parent |
| R062 | qualifications | verified_by | users.id | 0..many | False | M11 | PROTECT / NO ACTION | membership check |
| R063 | volunteer_tasks | org_id | organizations.id | 0..many | False | M11 | PROTECT / NO ACTION | tenant root |
| R064 | volunteer_tasks | profile_id | volunteer_profiles.id | 0..many | False | M11 | PROTECT / NO ACTION | same tenant or global parent |
| R065 | volunteer_tasks | incident_id | incidents.id | 0..many | False | M11 | PROTECT / NO ACTION | same tenant or global parent |
| R066 | volunteer_tasks | decision_id | dispatch_decisions.id | 0..many | False | M11 | PROTECT / NO ACTION | same tenant or global parent |
| R067 | volunteer_tasks | message_id | messages.id | 0..many | True | M11 | PROTECT / NO ACTION | same tenant or global parent |
| R068 | volunteer_tasks | assigned_by | users.id | 0..many | False | M11 | PROTECT / NO ACTION | membership check |
| R069 | dispatch_decisions | org_id | organizations.id | 0..many | False | M12 | PROTECT / NO ACTION | tenant root |
| R070 | dispatch_decisions | incident_id | incidents.id | 0..many | False | M12 | PROTECT / NO ACTION | same tenant or global parent |
| R071 | dispatch_decisions | actor_id | users.id | 0..many | False | M12 | PROTECT / NO ACTION | membership check |
| R072 | resources | org_id | organizations.id | 0..many | False | M13 | PROTECT / NO ACTION | tenant root |
| R073 | resource_status_events | org_id | organizations.id | 0..many | False | M13 | PROTECT / NO ACTION | tenant root |
| R074 | resource_status_events | resource_id | resources.id | 0..many | False | M13 | PROTECT / NO ACTION | same tenant or global parent |
| R075 | resource_status_events | assignment_id | assignments.id | 0..many | True | M13 | PROTECT / NO ACTION | same tenant or global parent |
| R076 | resource_status_events | actor_id | users.id | 0..many | False | M13 | PROTECT / NO ACTION | membership check |
| R077 | assignments | org_id | organizations.id | 0..many | False | M13 | PROTECT / NO ACTION | tenant root |
| R078 | assignments | resource_id | resources.id | 0..many | False | M13 | PROTECT / NO ACTION | same tenant or global parent |
| R079 | assignments | decision_id | dispatch_decisions.id | 0..many | False | M13 | PROTECT / NO ACTION | same tenant or global parent |
| R080 | assignments | assigned_by | users.id | 0..many | False | M13 | PROTECT / NO ACTION | membership check |
| R081 | assignments | accepted_by | users.id | 0..many | True | M13 | PROTECT / NO ACTION | membership check |
| R082 | hospitals | org_id | organizations.id | 0..many | False | M14 | PROTECT / NO ACTION | tenant root |
| R083 | hospital_capabilities | org_id | organizations.id | 0..many | False | M14 | PROTECT / NO ACTION | tenant root |
| R084 | hospital_capabilities | hospital_id | hospitals.id | 0..many | False | M14 | PROTECT / NO ACTION | same tenant or global parent |
| R085 | readiness_snapshots | org_id | organizations.id | 0..many | False | M14 | PROTECT / NO ACTION | tenant root |
| R086 | readiness_snapshots | hospital_id | hospitals.id | 0..many | False | M14 | PROTECT / NO ACTION | same tenant or global parent |
| R087 | readiness_snapshots | recorded_by | users.id | 0..many | False | M14 | PROTECT / NO ACTION | membership check |
| R088 | handovers | org_id | organizations.id | 0..many | False | M15 | PROTECT / NO ACTION | tenant root |
| R089 | handovers | victim_id | victims.id | 0..many | False | M15 | PROTECT / NO ACTION | same tenant or global parent |
| R090 | handovers | assignment_id | assignments.id | 0..many | False | M15 | PROTECT / NO ACTION | same tenant or global parent |
| R091 | handovers | hospital_id | hospitals.id | 0..many | False | M15 | PROTECT / NO ACTION | same tenant or global parent |
| R092 | handovers | created_by | users.id | 0..many | False | M15 | PROTECT / NO ACTION | membership check |
| R093 | handover_versions | org_id | organizations.id | 0..many | False | M15 | PROTECT / NO ACTION | tenant root |
| R094 | handover_versions | handover_id | handovers.id | 0..many | False | M15 | PROTECT / NO ACTION | same tenant or global parent |
| R095 | handover_versions | author_id | users.id | 0..many | False | M15 | PROTECT / NO ACTION | membership check |
| R096 | handover_versions | observation_id | victim_observations.id | 0..many | True | M15 | PROTECT / NO ACTION | same tenant or global parent |
| R097 | handover_versions | message_id | messages.id | 0..1 | True | M15 | PROTECT / NO ACTION | same tenant or global parent |
| R098 | handover_acknowledgements | org_id | organizations.id | 0..many | False | M15 | PROTECT / NO ACTION | tenant root |
| R099 | handover_acknowledgements | version_id | handover_versions.id | 0..1 | False | M15 | PROTECT / NO ACTION | same tenant or global parent |
| R100 | handover_acknowledgements | acknowledged_by | users.id | 0..many | False | M15 | PROTECT / NO ACTION | membership check |
| R101 | messages | org_id | organizations.id | 0..many | False | M16 | PROTECT / NO ACTION | tenant root |
| R102 | messages | incident_id | incidents.id | 0..many | False | M16 | PROTECT / NO ACTION | same tenant or global parent |
| R103 | messages | recipient_id | memberships.id | 0..many | False | M16 | PROTECT / NO ACTION | same tenant or global parent |
| R104 | messages | source_event_id | outbox_events.id | 0..many | False | M16 | PROTECT / NO ACTION | same tenant or global parent |
| R105 | delivery_attempts | org_id | organizations.id | 0..many | False | M16 | PROTECT / NO ACTION | tenant root |
| R106 | delivery_attempts | message_id | messages.id | 0..many | False | M16 | PROTECT / NO ACTION | same tenant or global parent |
| R107 | message_acknowledgements | org_id | organizations.id | 0..many | False | M16 | PROTECT / NO ACTION | tenant root |
| R108 | message_acknowledgements | message_id | messages.id | 0..1 | False | M16 | PROTECT / NO ACTION | same tenant or global parent |
| R109 | message_acknowledgements | actor_id | users.id | 0..many | False | M16 | PROTECT / NO ACTION | membership check |
| R110 | integration_configs | org_id | organizations.id | 0..many | False | M17 | PROTECT / NO ACTION | tenant root |
| R111 | external_references | org_id | organizations.id | 0..many | False | M17 | PROTECT / NO ACTION | tenant root |
| R112 | external_references | config_id | integration_configs.id | 0..many | False | M17 | PROTECT / NO ACTION | same tenant or global parent |
| R113 | external_references | resource_id | resources.id | 0..many | True | M17 | PROTECT / NO ACTION | same tenant or global parent |
| R114 | external_references | hospital_id | hospitals.id | 0..many | True | M17 | PROTECT / NO ACTION | same tenant or global parent |
| R115 | integration_attempts | org_id | organizations.id | 0..many | False | M17 | PROTECT / NO ACTION | tenant root |
| R116 | integration_attempts | config_id | integration_configs.id | 0..many | False | M17 | PROTECT / NO ACTION | same tenant or global parent |
| R117 | integration_attempts | reference_id | external_references.id | 0..many | True | M17 | PROTECT / NO ACTION | same tenant or global parent |
| R118 | simulation_runs | org_id | organizations.id | 0..many | False | M19 | PROTECT / NO ACTION | tenant root |
| R119 | simulation_runs | scenario_id | scenario_definitions.id | 0..many | False | M19 | PROTECT / NO ACTION | same tenant or global parent |
| R120 | simulation_runs | operator_id | users.id | 0..many | False | M19 | PROTECT / NO ACTION | membership check |
| R121 | scenario_definitions | org_id | organizations.id | 0..many | False | M19 | PROTECT / NO ACTION | tenant root |
| R122 | simulation_results | org_id | organizations.id | 0..many | False | M19 | PROTECT / NO ACTION | tenant root |
| R123 | simulation_results | run_id | simulation_runs.id | 0..many | False | M19 | PROTECT / NO ACTION | same tenant or global parent |
| R124 | report_receipts | org_id | organizations.id | 0..many | False | M03 | PROTECT / NO ACTION | tenant root |
| R125 | report_receipts | report_id | reports.id | 0..many | False | M03 | PROTECT / NO ACTION | same tenant or global parent |
| R126 | consumer_receipts | event_id | outbox_events.id | 0..many | False | M00 | PROTECT / NO ACTION | same tenant or global parent |

## E48 additions

| ID | Source | Column | Target | Parent to children | Optional | Owner | ORM and DB | Tenant rule |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R127 | hospital_access_grants | hospital_id | hospitals.id | 0..many | False | M14 | PROTECT / NO ACTION | hospital organization must equal membership organization; actors authorized in that scope |
| R128 | hospital_access_grants | membership_id | memberships.id | 0..many | False | M14 | PROTECT / NO ACTION | hospital organization must equal membership organization; actors authorized in that scope |
| R129 | hospital_access_grants | granted_by_id | users.id | 0..many | False | M14 | PROTECT / NO ACTION | hospital organization must equal membership organization; actors authorized in that scope |
| R130 | hospital_access_grants | revoked_by_id | users.id | 0..many | True | M14 | PROTECT / NO ACTION | hospital organization must equal membership organization; actors authorized in that scope |

M14 owns issuance and revocation. Require an authorized organization administrator, validate active coordinator membership and matching hospital organization, and commit the grant change and redacted M02 audit through owner services in one transaction. Serialize concurrent changes and allow one active hospital/membership pair. Revoke once without deleting history. Hospital-side operations check current membership, coordinator role, same organization and exact active grant, then deny when any condition fails.
