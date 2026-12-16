# Access paths

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

Ascending unless DESC appears. Backing means the constraint already provides this index. Do not add Django automatic FK or spatial indexes when covered here. No GIN proposed because queries target typed columns rather than document interiors. Evaluate extra writes, space, plan selectivity and duplicate ORM indexes using isolated representative fixtures and query plans in M00 and each domain phase. No benchmarks yet.


| ID | Table | Ordered keys | Type | Predicate | Query | Expected benefit | Cost | Owner | Backing |
|---|---|---|---|---|---|---|---|---|---|
| IX001 | outbox_events | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M00 | C0001 |
| IX002 | outbox_events | next_at, created_at | B-tree | state IN (pending,retry) | due pending and retry work | ordered lookup limits scans | key storage and write maintenance | M00 | — |
| IX003 | outbox_events | lease_until | B-tree | state=leased | recover abandoned leases | ordered lookup limits scans | key storage and write maintenance | M00 | — |
| IX004 | users | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M01 | C0022 |
| IX005 | users | login | B-tree | all | enforce login uniqueness | ordered lookup limits scans | key storage and write maintenance | M01 | C0030 |
| IX006 | organizations | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M01 | C0031 |
| IX007 | organizations | code | B-tree | all | enforce code uniqueness | ordered lookup limits scans | key storage and write maintenance | M01 | C0043 |
| IX008 | memberships | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M01 | C0044 |
| IX009 | memberships | org_id, user_id, role | B-tree | all | enforce org_id,user_id,role uniqueness | ordered lookup limits scans | key storage and write maintenance | M01 | C0057 |
| IX010 | memberships | user_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M01 | — |
| IX011 | audit_events | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M02 | C0058 |
| IX012 | audit_events | org_id, created_at DESC | B-tree | all | scoped audit timeline | ordered lookup limits scans | key storage and write maintenance | M02 | — |
| IX013 | audit_events | actor_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M02 | — |
| IX014 | security_events | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M02 | C0072 |
| IX015 | security_events | correlation_id | B-tree | all | denial lookup | ordered lookup limits scans | key storage and write maintenance | M02 | — |
| IX016 | security_events | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M02 | — |
| IX017 | security_events | actor_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M02 | — |
| IX018 | reports | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M03 | C0084 |
| IX019 | reports | point | GiST | all | proximity in metres | prune spatial candidates | spatial tree maintenance | M03 | — |
| IX020 | reports | org_id, client_uuid | B-tree | all | enforce org_id,client_uuid uniqueness | ordered lookup limits scans | key storage and write maintenance | M03 | C0103 |
| IX021 | reports | org_id, created_at DESC | B-tree | all | recent intake | ordered lookup limits scans | key storage and write maintenance | M03 | — |
| IX022 | reports | reporter_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M03 | — |
| IX023 | report_addenda | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M03 | C0106 |
| IX024 | report_addenda | report_id, operation_id | B-tree | all | enforce report_id,operation_id uniqueness | ordered lookup limits scans | key storage and write maintenance | M03 | C0117 |
| IX025 | report_addenda | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M03 | — |
| IX026 | report_addenda | author_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M03 | — |
| IX027 | report_addenda | receipt_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M03 | — |
| IX028 | attachments | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M03 | C0119 |
| IX029 | attachments | org_id, storage_key | B-tree | all | enforce org_id,storage_key uniqueness | ordered lookup limits scans | key storage and write maintenance | M03 | C0133 |
| IX030 | attachments | report_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M03 | — |
| IX031 | location_observations | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M04 | C0134 |
| IX032 | location_observations | point | GiST | all | proximity in metres | prune spatial candidates | spatial tree maintenance | M04 | — |
| IX033 | location_observations | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M04 | — |
| IX034 | location_observations | report_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M04 | — |
| IX035 | location_observations | recorded_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M04 | — |
| IX036 | location_resolutions | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M04 | C0147 |
| IX037 | location_resolutions | point | GiST | all | proximity in metres | prune spatial candidates | spatial tree maintenance | M04 | — |
| IX038 | location_resolutions | observation_id, revision | B-tree | all | enforce observation_id,revision uniqueness | ordered lookup limits scans | key storage and write maintenance | M04 | C0161 |
| IX039 | location_resolutions | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M04 | — |
| IX040 | location_resolutions | reviewer_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M04 | — |
| IX041 | idempotency_records | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M05 | C0163 |
| IX042 | idempotency_records | org_id, operation, principal_digest, client_uuid | B-tree | all | enforce org_id,operation,principal_digest,client_uuid uniqueness | ordered lookup limits scans | key storage and write maintenance | M05 | C0182 |
| IX043 | idempotency_records | expires_at | B-tree | all | expiry sweep | ordered lookup limits scans | key storage and write maintenance | M05 | — |
| IX044 | idempotency_records | result_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M05 | — |
| IX045 | ai_jobs | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M06 | C0184 |
| IX046 | ai_jobs | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M06 | — |
| IX047 | ai_jobs | report_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M06 | — |
| IX048 | ai_jobs | attachment_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M06 | — |
| IX049 | ai_suggestions | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M06 | C0203 |
| IX050 | ai_suggestions | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M06 | — |
| IX051 | ai_suggestions | job_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M06 | — |
| IX052 | ai_suggestions | reviewer_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M06 | — |
| IX053 | incidents | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M07 | C0220 |
| IX054 | incidents | org_id, state, created_at DESC | B-tree | all | scoped review queue | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX055 | incidents | opened_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX056 | incidents | resolution_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX057 | incident_reports | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M07 | C0232 |
| IX058 | incident_reports | report_id | B-tree | unlinked_at IS NULL | enforce report_id uniqueness | ordered lookup limits scans | key storage and write maintenance | M07 | C0248 |
| IX059 | incident_reports | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX060 | incident_reports | incident_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX061 | incident_reports | report_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX062 | incident_reports | linked_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX063 | incident_reports | unlinked_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX064 | match_candidates | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M07 | C0250 |
| IX065 | match_candidates | incident_id, report_id | B-tree | state=pending | enforce incident_id,report_id uniqueness | ordered lookup limits scans | key storage and write maintenance | M07 | C0268 |
| IX066 | match_candidates | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX067 | match_candidates | report_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX068 | match_candidates | incident_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX069 | match_candidates | reviewer_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX070 | incident_events | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M07 | C0269 |
| IX071 | incident_events | incident_id, sequence | B-tree | all | enforce incident_id,sequence uniqueness | ordered lookup limits scans | key storage and write maintenance | M07 | C0286 |
| IX072 | incident_events | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX073 | incident_events | actor_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX074 | incident_events | link_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M07 | — |
| IX075 | hazard_observations | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M08 | C0287 |
| IX076 | hazard_observations | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M08 | — |
| IX077 | hazard_observations | incident_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M08 | — |
| IX078 | hazard_observations | report_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M08 | — |
| IX079 | hazard_observations | supersedes_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M08 | — |
| IX080 | hazard_observations | reviewer_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M08 | — |
| IX081 | victims | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M09 | C0306 |
| IX082 | victims | incident_id, alias | B-tree | all | enforce incident_id,alias uniqueness | ordered lookup limits scans | key storage and write maintenance | M09 | C0314 |
| IX083 | victims | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M09 | — |
| IX084 | victim_observations | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M09 | C0315 |
| IX085 | victim_observations | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M09 | — |
| IX086 | victim_observations | victim_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M09 | — |
| IX087 | victim_observations | observer_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M09 | — |
| IX088 | guidance_articles | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M10 | C0326 |
| IX089 | guidance_articles | topic | B-tree | all | enforce topic uniqueness | ordered lookup limits scans | key storage and write maintenance | M10 | C0330 |
| IX090 | guidance_versions | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M10 | C0331 |
| IX091 | guidance_versions | article_id, language, revision | B-tree | all | enforce article_id,language,revision uniqueness | ordered lookup limits scans | key storage and write maintenance | M10 | C0348 |
| IX092 | guidance_versions | article_id, language | B-tree | state=published | enforce article_id,language uniqueness | ordered lookup limits scans | key storage and write maintenance | M10 | C0349 |
| IX093 | guidance_versions | approved_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M10 | — |
| IX094 | volunteer_profiles | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M11 | C0351 |
| IX095 | volunteer_profiles | org_id, user_id | B-tree | all | enforce org_id,user_id uniqueness | ordered lookup limits scans | key storage and write maintenance | M11 | C0365 |
| IX096 | volunteer_profiles | user_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M11 | — |
| IX097 | volunteer_profiles | reviewer_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M11 | — |
| IX098 | qualifications | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M11 | C0367 |
| IX099 | qualifications | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M11 | — |
| IX100 | qualifications | profile_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M11 | — |
| IX101 | qualifications | verified_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M11 | — |
| IX102 | volunteer_tasks | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M11 | C0380 |
| IX103 | volunteer_tasks | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M11 | — |
| IX104 | volunteer_tasks | profile_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M11 | — |
| IX105 | volunteer_tasks | incident_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M11 | — |
| IX106 | volunteer_tasks | decision_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M11 | — |
| IX107 | volunteer_tasks | message_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M11 | — |
| IX108 | volunteer_tasks | assigned_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M11 | — |
| IX109 | dispatch_decisions | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M12 | C0398 |
| IX110 | dispatch_decisions | org_id, operation_id | B-tree | all | enforce org_id,operation_id uniqueness | ordered lookup limits scans | key storage and write maintenance | M12 | C0411 |
| IX111 | dispatch_decisions | incident_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M12 | — |
| IX112 | dispatch_decisions | actor_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M12 | — |
| IX113 | resources | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M13 | C0412 |
| IX114 | resources | org_id, code | B-tree | all | enforce org_id,code uniqueness | ordered lookup limits scans | key storage and write maintenance | M13 | C0425 |
| IX115 | resources | org_id, state, category | B-tree | all | availability shortlist | ordered lookup limits scans | key storage and write maintenance | M13 | — |
| IX116 | resource_status_events | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M13 | C0426 |
| IX117 | resource_status_events | resource_id, sequence | B-tree | all | enforce resource_id,sequence uniqueness | ordered lookup limits scans | key storage and write maintenance | M13 | C0442 |
| IX118 | resource_status_events | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M13 | — |
| IX119 | resource_status_events | assignment_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M13 | — |
| IX120 | resource_status_events | actor_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M13 | — |
| IX121 | assignments | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M13 | C0443 |
| IX122 | assignments | resource_id | B-tree | state IN (reserved,accepted,active) | enforce resource_id uniqueness | ordered lookup limits scans | key storage and write maintenance | M13 | C0459 |
| IX123 | assignments | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M13 | — |
| IX124 | assignments | resource_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M13 | — |
| IX125 | assignments | decision_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M13 | — |
| IX126 | assignments | assigned_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M13 | — |
| IX127 | assignments | accepted_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M13 | — |
| IX128 | hospitals | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M14 | C0461 |
| IX129 | hospitals | org_id, code | B-tree | all | enforce org_id,code uniqueness | ordered lookup limits scans | key storage and write maintenance | M14 | C0471 |
| IX130 | hospital_capabilities | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M14 | C0472 |
| IX131 | hospital_capabilities | hospital_id, capability | B-tree | all | enforce hospital_id,capability uniqueness | ordered lookup limits scans | key storage and write maintenance | M14 | C0480 |
| IX132 | hospital_capabilities | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M14 | — |
| IX133 | readiness_snapshots | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M14 | C0481 |
| IX134 | readiness_snapshots | hospital_id, observed_at DESC, created_at DESC | B-tree | all | latest readiness | ordered lookup limits scans | key storage and write maintenance | M14 | — |
| IX135 | readiness_snapshots | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M14 | — |
| IX136 | readiness_snapshots | recorded_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M14 | — |
| IX137 | handovers | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M15 | C0491 |
| IX138 | handovers | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M15 | — |
| IX139 | handovers | victim_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M15 | — |
| IX140 | handovers | assignment_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M15 | — |
| IX141 | handovers | hospital_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M15 | — |
| IX142 | handovers | created_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M15 | — |
| IX143 | handover_versions | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M15 | C0508 |
| IX144 | handover_versions | handover_id, revision | B-tree | all | enforce handover_id,revision uniqueness | ordered lookup limits scans | key storage and write maintenance | M15 | C0524 |
| IX145 | handover_versions | message_id | B-tree | all | enforce message_id uniqueness | ordered lookup limits scans | key storage and write maintenance | M15 | C0525 |
| IX146 | handover_versions | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M15 | — |
| IX147 | handover_versions | author_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M15 | — |
| IX148 | handover_versions | observation_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M15 | — |
| IX149 | handover_acknowledgements | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M15 | C0526 |
| IX150 | handover_acknowledgements | version_id | B-tree | all | enforce version_id uniqueness | ordered lookup limits scans | key storage and write maintenance | M15 | C0534 |
| IX151 | handover_acknowledgements | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M15 | — |
| IX152 | handover_acknowledgements | acknowledged_by | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M15 | — |
| IX153 | messages | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M16 | C0535 |
| IX154 | messages | source_event_id, recipient_id | B-tree | all | enforce source_event_id,recipient_id uniqueness | ordered lookup limits scans | key storage and write maintenance | M16 | C0552 |
| IX155 | messages | org_id, state, created_at | B-tree | all | pending simulations | ordered lookup limits scans | key storage and write maintenance | M16 | — |
| IX156 | messages | incident_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M16 | — |
| IX157 | messages | recipient_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M16 | — |
| IX158 | delivery_attempts | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M16 | C0553 |
| IX159 | delivery_attempts | message_id, attempt | B-tree | all | enforce message_id,attempt uniqueness | ordered lookup limits scans | key storage and write maintenance | M16 | C0564 |
| IX160 | delivery_attempts | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M16 | — |
| IX161 | message_acknowledgements | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M16 | C0565 |
| IX162 | message_acknowledgements | message_id | B-tree | all | enforce message_id uniqueness | ordered lookup limits scans | key storage and write maintenance | M16 | C0573 |
| IX163 | message_acknowledgements | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M16 | — |
| IX164 | message_acknowledgements | actor_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M16 | — |
| IX165 | integration_configs | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M17 | C0574 |
| IX166 | integration_configs | org_id, adapter | B-tree | all | enforce org_id,adapter uniqueness | ordered lookup limits scans | key storage and write maintenance | M17 | C0585 |
| IX167 | external_references | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M17 | C0587 |
| IX168 | external_references | config_id, mock_key | B-tree | all | enforce config_id,mock_key uniqueness | ordered lookup limits scans | key storage and write maintenance | M17 | C0597 |
| IX169 | external_references | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M17 | — |
| IX170 | external_references | resource_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M17 | — |
| IX171 | external_references | hospital_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M17 | — |
| IX172 | integration_attempts | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M17 | C0599 |
| IX173 | integration_attempts | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M17 | — |
| IX174 | integration_attempts | config_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M17 | — |
| IX175 | integration_attempts | reference_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M17 | — |
| IX176 | simulation_runs | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M19 | C0610 |
| IX177 | simulation_runs | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M19 | — |
| IX178 | simulation_runs | scenario_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M19 | — |
| IX179 | simulation_runs | operator_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M19 | — |
| IX180 | scenario_definitions | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M19 | C0628 |
| IX181 | scenario_definitions | org_id, code, revision | B-tree | all | enforce org_id,code,revision uniqueness | ordered lookup limits scans | key storage and write maintenance | M19 | C0640 |
| IX182 | simulation_results | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M19 | C0641 |
| IX183 | simulation_results | run_id, checkpoint | B-tree | all | enforce run_id,checkpoint uniqueness | ordered lookup limits scans | key storage and write maintenance | M19 | C0653 |
| IX184 | simulation_results | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M19 | — |
| IX185 | report_receipts | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M03 | C0654 |
| IX186 | report_receipts | verifier | B-tree | all | enforce verifier uniqueness | ordered lookup limits scans | key storage and write maintenance | M03 | C0666 |
| IX187 | report_receipts | report_id | B-tree | revoked_at IS NULL | enforce report_id uniqueness | ordered lookup limits scans | key storage and write maintenance | M03 | C0667 |
| IX188 | report_receipts | org_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M03 | — |
| IX189 | report_receipts | report_id | B-tree | all | parent lookup and protected delete | ordered lookup limits scans | key storage and write maintenance | M03 | — |
| IX190 | consumer_receipts | id | B-tree | all | identity lookup | ordered lookup limits scans | key storage and write maintenance | M00 | C0668 |
| IX191 | consumer_receipts | event_id, consumer | B-tree | all | enforce event_id,consumer uniqueness | ordered lookup limits scans | key storage and write maintenance | M00 | C0674 |

Index review found no identical definitions or unconditional B-tree prefix substitutes for the additional indexes. Keep integrity-backed indexes. Treat additional query indexes as candidates and require owner-phase query-plan evidence before including them in migrations.

## E48 additions

| ID | Table | Ordered keys | Type | Predicate | Query | Expected benefit | Cost | Owner | Backing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| IX192 | hospital_access_grants | id | B-tree | all | grant identity | bounded indexed lookup | B-tree maintenance | M14 | C0675 |
| IX193 | hospital_access_grants | hospital_id, membership_id | B-tree | revoked_at IS NULL | active facility access | bounded indexed lookup | B-tree maintenance | M14 | C0684 |
