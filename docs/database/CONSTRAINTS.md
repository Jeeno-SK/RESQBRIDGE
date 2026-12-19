# Integrity register

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

NN is NOT NULL. PK includes uniqueness and required identity. Partial uniqueness uses a conditional unique index. Rules are descriptions, not executable expressions. Roll back violations and return a redacted domain error. A matching replay may return its existing authorized result only after fingerprint comparison. See [transactions](TRANSACTIONS.md) for cross-row validation, authorization, review, append-only enforcement and ordering beyond simple checks.


| ID | Table | Columns | Type | Business rule | FR | Failure | Test |
|---|---|---|---|---|---|---|---|
| C0001 | outbox_events | id | PK | unique non-null identity | FR-M00-008 | reject invalid identity | DB-TC-001 |
| C0002 | outbox_events | created_at | NN | required | FR-M00-008 | reject omission | DB-TC-001 |
| C0003 | outbox_events | event_type | NN | required | FR-M00-008 | reject omission | DB-TC-001 |
| C0004 | outbox_events | event_type | CHECK | event_type trimmed length > 0 | FR-M00-008 | reject invalid value | DB-TC-001 |
| C0005 | outbox_events | schema_version | NN | required | FR-M00-008 | reject omission | DB-TC-001 |
| C0006 | outbox_events | schema_version | CHECK | schema_version > 0 | FR-M00-008 | reject invalid value | DB-TC-001 |
| C0007 | outbox_events | aggregate_type | NN | required | FR-M00-008 | reject omission | DB-TC-001 |
| C0008 | outbox_events | aggregate_type | CHECK | aggregate_type trimmed length > 0 | FR-M00-008 | reject invalid value | DB-TC-001 |
| C0009 | outbox_events | aggregate_id | NN | required | FR-M00-008 | reject omission | DB-TC-001 |
| C0010 | outbox_events | correlation_id | NN | required | FR-M00-008 | reject omission | DB-TC-001 |
| C0011 | outbox_events | payload | NN | required | FR-M00-008 | reject omission | DB-TC-001 |
| C0012 | outbox_events | payload | CHECK | payload JSON object only | FR-M00-008 | reject invalid value | DB-TC-001 |
| C0013 | outbox_events | attempts | NN | required | FR-M00-008 | reject omission | DB-TC-001 |
| C0014 | outbox_events | attempts | CHECK | attempts >= 0 | FR-M00-008 | reject invalid value | DB-TC-001 |
| C0015 | outbox_events | failure_code | CHECK | failure_code trimmed length > 0 | FR-M00-008 | reject invalid value | DB-TC-001 |
| C0016 | outbox_events | state | NN | required | FR-M00-008 | reject omission | DB-TC-001 |
| C0018 | outbox_events | state | CHECK | one of pending, leased, done, retry, failed | FR-M00-008 | reject invalid value | DB-TC-001 |
| C0019 | outbox_events | version | NN | required | FR-M00-008 | reject omission | DB-TC-001 |
| C0020 | outbox_events | version | CHECK | version > 0 | FR-M00-008 | reject invalid value | DB-TC-001 |
| C0021 | outbox_events | state, completed_at | CHECK | completion time present exactly when done | FR-M00-008 | reject invalid value | DB-TC-001 |
| C0022 | users | id | PK | unique non-null identity | FR-M01-001 | reject invalid identity | DB-TC-002 |
| C0023 | users | created_at | NN | required | FR-M01-001 | reject omission | DB-TC-002 |
| C0024 | users | login | NN | required | FR-M01-001 | reject omission | DB-TC-002 |
| C0025 | users | login | CHECK | login trimmed length > 0 | FR-M01-001 | reject invalid value | DB-TC-002 |
| C0026 | users | password | NN | required | FR-M01-001 | reject omission | DB-TC-002 |
| C0027 | users | is_active | NN | required | FR-M01-001 | reject omission | DB-TC-002 |
| C0028 | users | version | NN | required | FR-M01-001 | reject omission | DB-TC-002 |
| C0029 | users | version | CHECK | version > 0 | FR-M01-001 | reject invalid value | DB-TC-002 |
| C0030 | users | login | UNIQUE | distinct combination | FR-M01-001 | rollback conflict and compare replay | DB-TC-002 |
| C0031 | organizations | id | PK | unique non-null identity | FR-M01-003 | reject invalid identity | DB-TC-003 |
| C0032 | organizations | created_at | NN | required | FR-M01-003 | reject omission | DB-TC-003 |
| C0033 | organizations | code | NN | required | FR-M01-003 | reject omission | DB-TC-003 |
| C0034 | organizations | code | CHECK | code trimmed length > 0 | FR-M01-003 | reject invalid value | DB-TC-003 |
| C0035 | organizations | display_name | NN | required | FR-M01-003 | reject omission | DB-TC-003 |
| C0036 | organizations | display_name | CHECK | display_name trimmed length > 0 | FR-M01-003 | reject invalid value | DB-TC-003 |
| C0037 | organizations | intake | NN | required | FR-M01-003 | reject omission | DB-TC-003 |
| C0038 | organizations | state | NN | required | FR-M01-003 | reject omission | DB-TC-003 |
| C0040 | organizations | state | CHECK | one of active, inactive | FR-M01-003 | reject invalid value | DB-TC-003 |
| C0041 | organizations | version | NN | required | FR-M01-003 | reject omission | DB-TC-003 |
| C0042 | organizations | version | CHECK | version > 0 | FR-M01-003 | reject invalid value | DB-TC-003 |
| C0043 | organizations | code | UNIQUE | distinct combination | FR-M01-003 | rollback conflict and compare replay | DB-TC-003 |
| C0044 | memberships | id | PK | unique non-null identity | FR-M01-004 | reject invalid identity | DB-TC-004 |
| C0045 | memberships | created_at | NN | required | FR-M01-004 | reject omission | DB-TC-004 |
| C0046 | memberships | org_id | FK | organizations.id | FR-M01-004 | reject orphan or protected removal | DB-TC-004 |
| C0047 | memberships | org_id | NN | required | FR-M01-004 | reject omission | DB-TC-004 |
| C0048 | memberships | user_id | FK | users.id | FR-M01-004 | reject orphan or protected removal | DB-TC-004 |
| C0049 | memberships | user_id | NN | required | FR-M01-004 | reject omission | DB-TC-004 |
| C0050 | memberships | role | NN | required | FR-M01-004 | reject omission | DB-TC-004 |
| C0051 | memberships | role | CHECK | role trimmed length > 0 | FR-M01-004 | reject invalid value | DB-TC-004 |
| C0052 | memberships | state | NN | required | FR-M01-004 | reject omission | DB-TC-004 |
| C0054 | memberships | state | CHECK | one of pending, active, revoked, suspended | FR-M01-004 | reject invalid value | DB-TC-004 |
| C0055 | memberships | version | NN | required | FR-M01-004 | reject omission | DB-TC-004 |
| C0056 | memberships | version | CHECK | version > 0 | FR-M01-004 | reject invalid value | DB-TC-004 |
| C0057 | memberships | org_id, user_id, role | UNIQUE | distinct combination | FR-M01-004 | rollback conflict and compare replay | DB-TC-004 |
| C0058 | audit_events | id | PK | unique non-null identity | FR-M02-002 | reject invalid identity | DB-TC-005 |
| C0059 | audit_events | created_at | NN | required | FR-M02-002 | reject omission | DB-TC-005 |
| C0060 | audit_events | org_id | FK | organizations.id | FR-M02-002 | reject orphan or protected removal | DB-TC-005 |
| C0061 | audit_events | actor_id | FK | users.id | FR-M02-002 | reject orphan or protected removal | DB-TC-005 |
| C0062 | audit_events | action | NN | required | FR-M02-002 | reject omission | DB-TC-005 |
| C0063 | audit_events | action | CHECK | action trimmed length > 0 | FR-M02-002 | reject invalid value | DB-TC-005 |
| C0064 | audit_events | target_type | NN | required | FR-M02-002 | reject omission | DB-TC-005 |
| C0065 | audit_events | target_type | CHECK | target_type trimmed length > 0 | FR-M02-002 | reject invalid value | DB-TC-005 |
| C0066 | audit_events | target_id | NN | required | FR-M02-002 | reject omission | DB-TC-005 |
| C0067 | audit_events | correlation_id | NN | required | FR-M02-002 | reject omission | DB-TC-005 |
| C0068 | audit_events | outcome | NN | required | FR-M02-002 | reject omission | DB-TC-005 |
| C0069 | audit_events | outcome | CHECK | outcome trimmed length > 0 | FR-M02-002 | reject invalid value | DB-TC-005 |
| C0070 | audit_events | metadata | NN | required | FR-M02-002 | reject omission | DB-TC-005 |
| C0071 | audit_events | metadata | CHECK | metadata JSON object only | FR-M02-002 | reject invalid value | DB-TC-005 |
| C0072 | security_events | id | PK | unique non-null identity | FR-M02-001 | reject invalid identity | DB-TC-006 |
| C0073 | security_events | created_at | NN | required | FR-M02-001 | reject omission | DB-TC-006 |
| C0074 | security_events | org_id | FK | organizations.id | FR-M02-001 | reject orphan or protected removal | DB-TC-006 |
| C0075 | security_events | actor_id | FK | users.id | FR-M02-001 | reject orphan or protected removal | DB-TC-006 |
| C0076 | security_events | action | NN | required | FR-M02-001 | reject omission | DB-TC-006 |
| C0077 | security_events | action | CHECK | action trimmed length > 0 | FR-M02-001 | reject invalid value | DB-TC-006 |
| C0078 | security_events | target_type | CHECK | target_type trimmed length > 0 | FR-M02-001 | reject invalid value | DB-TC-006 |
| C0079 | security_events | correlation_id | NN | required | FR-M02-001 | reject omission | DB-TC-006 |
| C0080 | security_events | outcome | NN | required | FR-M02-001 | reject omission | DB-TC-006 |
| C0081 | security_events | outcome | CHECK | outcome trimmed length > 0 | FR-M02-001 | reject invalid value | DB-TC-006 |
| C0082 | security_events | metadata | NN | required | FR-M02-001 | reject omission | DB-TC-006 |
| C0083 | security_events | metadata | CHECK | metadata JSON object only | FR-M02-001 | reject invalid value | DB-TC-006 |
| C0084 | reports | id | PK | unique non-null identity | FR-M03-006 | reject invalid identity | DB-TC-007 |
| C0085 | reports | created_at | NN | required | FR-M03-006 | reject omission | DB-TC-007 |
| C0086 | reports | org_id | FK | organizations.id | FR-M03-006 | reject orphan or protected removal | DB-TC-007 |
| C0087 | reports | org_id | NN | required | FR-M03-006 | reject omission | DB-TC-007 |
| C0088 | reports | client_uuid | NN | required | FR-M03-006 | reject omission | DB-TC-007 |
| C0089 | reports | fingerprint | NN | required | FR-M03-006 | reject omission | DB-TC-007 |
| C0090 | reports | fingerprint | CHECK | fingerprint 64 lowercase hex characters | FR-M03-006 | reject invalid value | DB-TC-007 |
| C0091 | reports | reporter_id | FK | users.id | FR-M03-006 | reject orphan or protected removal | DB-TC-007 |
| C0092 | reports | description | NN | required | FR-M03-006 | reject omission | DB-TC-007 |
| C0093 | reports | description | CHECK | description trimmed length > 0 | FR-M03-006 | reject invalid value | DB-TC-007 |
| C0094 | reports | language | NN | required | FR-M03-006 | reject omission | DB-TC-007 |
| C0095 | reports | language | CHECK | language in en, ta | FR-M03-006 | reject invalid value | DB-TC-007 |
| C0096 | reports | victim_estimate | CHECK | victim_estimate >= 0 | FR-M03-006 | reject invalid value | DB-TC-007 |
| C0097 | reports | point | CHECK | point nonempty and longitude [-180,180] and latitude [-90,90] | FR-M03-006 | reject invalid value | DB-TC-007 |
| C0098 | reports | accuracy_m | CHECK | accuracy_m >= 0 | FR-M03-006 | reject invalid value | DB-TC-007 |
| C0099 | reports | source | NN | required | FR-M03-006 | reject omission | DB-TC-007 |
| C0100 | reports | source | CHECK | source trimmed length > 0 | FR-M03-006 | reject invalid value | DB-TC-007 |
| C0101 | reports | location_note | CHECK | location_note trimmed length > 0 | FR-M03-006 | reject invalid value | DB-TC-007 |
| C0102 | reports | hazards | CHECK | hazards trimmed length > 0 | FR-M03-006 | reject invalid value | DB-TC-007 |
| C0103 | reports | org_id, client_uuid | UNIQUE | distinct combination | FR-M03-006 | rollback conflict and compare replay | DB-TC-007 |
| C0104 | reports | accuracy_m, point | CHECK | accuracy requires point | FR-M03-006 | reject invalid value | DB-TC-007 |
| C0105 | reports | source | CHECK | in device, manual, unknown, unavailable | FR-M03-006 | reject invalid value | DB-TC-007 |
| C0106 | report_addenda | id | PK | unique non-null identity | FR-M03-009 | reject invalid identity | DB-TC-008 |
| C0107 | report_addenda | created_at | NN | required | FR-M03-009 | reject omission | DB-TC-008 |
| C0108 | report_addenda | org_id | FK | organizations.id | FR-M03-009 | reject orphan or protected removal | DB-TC-008 |
| C0109 | report_addenda | org_id | NN | required | FR-M03-009 | reject omission | DB-TC-008 |
| C0110 | report_addenda | report_id | FK | reports.id | FR-M03-009 | reject orphan or protected removal | DB-TC-008 |
| C0111 | report_addenda | report_id | NN | required | FR-M03-009 | reject omission | DB-TC-008 |
| C0112 | report_addenda | author_id | FK | users.id | FR-M03-009 | reject orphan or protected removal | DB-TC-008 |
| C0113 | report_addenda | receipt_id | FK | report_receipts.id | FR-M03-009 | reject orphan or protected removal | DB-TC-008 |
| C0114 | report_addenda | correction | NN | required | FR-M03-009 | reject omission | DB-TC-008 |
| C0115 | report_addenda | correction | CHECK | correction trimmed length > 0 | FR-M03-009 | reject invalid value | DB-TC-008 |
| C0116 | report_addenda | operation_id | NN | required | FR-M03-009 | reject omission | DB-TC-008 |
| C0117 | report_addenda | report_id, operation_id | UNIQUE | distinct combination | FR-M03-009 | rollback conflict and compare replay | DB-TC-008 |
| C0118 | report_addenda | author_id, receipt_id | CHECK | exactly one proof source present | FR-M03-009 | reject invalid value | DB-TC-008 |
| C0119 | attachments | id | PK | unique non-null identity | FR-M03-008 | reject invalid identity | DB-TC-009 |
| C0120 | attachments | created_at | NN | required | FR-M03-008 | reject omission | DB-TC-009 |
| C0121 | attachments | org_id | FK | organizations.id | FR-M03-008 | reject orphan or protected removal | DB-TC-009 |
| C0122 | attachments | org_id | NN | required | FR-M03-008 | reject omission | DB-TC-009 |
| C0123 | attachments | report_id | FK | reports.id | FR-M03-008 | reject orphan or protected removal | DB-TC-009 |
| C0124 | attachments | report_id | NN | required | FR-M03-008 | reject omission | DB-TC-009 |
| C0125 | attachments | storage_key | NN | required | FR-M03-008 | reject omission | DB-TC-009 |
| C0126 | attachments | storage_key | CHECK | storage_key trimmed length > 0 | FR-M03-008 | reject invalid value | DB-TC-009 |
| C0127 | attachments | media_type | NN | required | FR-M03-008 | reject omission | DB-TC-009 |
| C0128 | attachments | media_type | CHECK | media_type trimmed length > 0 | FR-M03-008 | reject invalid value | DB-TC-009 |
| C0129 | attachments | byte_count | NN | required | FR-M03-008 | reject omission | DB-TC-009 |
| C0130 | attachments | byte_count | CHECK | byte_count >= 0 | FR-M03-008 | reject invalid value | DB-TC-009 |
| C0131 | attachments | checksum | NN | required | FR-M03-008 | reject omission | DB-TC-009 |
| C0132 | attachments | checksum | CHECK | checksum 64 lowercase hex characters | FR-M03-008 | reject invalid value | DB-TC-009 |
| C0133 | attachments | org_id, storage_key | UNIQUE | distinct combination | FR-M03-008 | rollback conflict and compare replay | DB-TC-009 |
| C0134 | location_observations | id | PK | unique non-null identity | FR-M04-002 | reject invalid identity | DB-TC-010 |
| C0135 | location_observations | created_at | NN | required | FR-M04-002 | reject omission | DB-TC-010 |
| C0136 | location_observations | org_id | FK | organizations.id | FR-M04-002 | reject orphan or protected removal | DB-TC-010 |
| C0137 | location_observations | org_id | NN | required | FR-M04-002 | reject omission | DB-TC-010 |
| C0138 | location_observations | report_id | FK | reports.id | FR-M04-002 | reject orphan or protected removal | DB-TC-010 |
| C0139 | location_observations | report_id | NN | required | FR-M04-002 | reject omission | DB-TC-010 |
| C0140 | location_observations | point | CHECK | point nonempty and longitude [-180,180] and latitude [-90,90] | FR-M04-002 | reject invalid value | DB-TC-010 |
| C0141 | location_observations | accuracy_m | CHECK | accuracy_m >= 0 | FR-M04-002 | reject invalid value | DB-TC-010 |
| C0142 | location_observations | source | NN | required | FR-M04-002 | reject omission | DB-TC-010 |
| C0143 | location_observations | source | CHECK | source trimmed length > 0 | FR-M04-002 | reject invalid value | DB-TC-010 |
| C0144 | location_observations | note | CHECK | note trimmed length > 0 | FR-M04-002 | reject invalid value | DB-TC-010 |
| C0145 | location_observations | recorded_by | FK | users.id | FR-M04-002 | reject orphan or protected removal | DB-TC-010 |
| C0146 | location_observations | accuracy_m, point | CHECK | accuracy requires point | FR-M04-002 | reject invalid value | DB-TC-010 |
| C0147 | location_resolutions | id | PK | unique non-null identity | FR-M04-006 | reject invalid identity | DB-TC-011 |
| C0148 | location_resolutions | created_at | NN | required | FR-M04-006 | reject omission | DB-TC-011 |
| C0149 | location_resolutions | org_id | FK | organizations.id | FR-M04-006 | reject orphan or protected removal | DB-TC-011 |
| C0150 | location_resolutions | org_id | NN | required | FR-M04-006 | reject omission | DB-TC-011 |
| C0151 | location_resolutions | observation_id | FK | location_observations.id | FR-M04-006 | reject orphan or protected removal | DB-TC-011 |
| C0152 | location_resolutions | observation_id | NN | required | FR-M04-006 | reject omission | DB-TC-011 |
| C0153 | location_resolutions | point | CHECK | point nonempty and longitude [-180,180] and latitude [-90,90] | FR-M04-006 | reject invalid value | DB-TC-011 |
| C0154 | location_resolutions | accuracy_m | CHECK | accuracy_m >= 0 | FR-M04-006 | reject invalid value | DB-TC-011 |
| C0155 | location_resolutions | revision | NN | required | FR-M04-006 | reject omission | DB-TC-011 |
| C0156 | location_resolutions | revision | CHECK | revision > 0 | FR-M04-006 | reject invalid value | DB-TC-011 |
| C0157 | location_resolutions | reviewer_id | FK | users.id | FR-M04-006 | reject orphan or protected removal | DB-TC-011 |
| C0158 | location_resolutions | reviewer_id | NN | required | FR-M04-006 | reject omission | DB-TC-011 |
| C0159 | location_resolutions | rationale | NN | required | FR-M04-006 | reject omission | DB-TC-011 |
| C0160 | location_resolutions | rationale | CHECK | rationale trimmed length > 0 | FR-M04-006 | reject invalid value | DB-TC-011 |
| C0161 | location_resolutions | observation_id, revision | UNIQUE | distinct combination | FR-M04-006 | rollback conflict and compare replay | DB-TC-011 |
| C0162 | location_resolutions | accuracy_m, point | CHECK | accuracy requires point | FR-M04-006 | reject invalid value | DB-TC-011 |
| C0163 | idempotency_records | id | PK | unique non-null identity | FR-M05-005 | reject invalid identity | DB-TC-012 |
| C0164 | idempotency_records | created_at | NN | required | FR-M05-005 | reject omission | DB-TC-012 |
| C0165 | idempotency_records | org_id | FK | organizations.id | FR-M05-005 | reject orphan or protected removal | DB-TC-012 |
| C0166 | idempotency_records | org_id | NN | required | FR-M05-005 | reject omission | DB-TC-012 |
| C0167 | idempotency_records | operation | NN | required | FR-M05-005 | reject omission | DB-TC-012 |
| C0168 | idempotency_records | operation | CHECK | operation trimmed length > 0 | FR-M05-005 | reject invalid value | DB-TC-012 |
| C0169 | idempotency_records | principal_digest | NN | required | FR-M05-005 | reject omission | DB-TC-012 |
| C0170 | idempotency_records | principal_digest | CHECK | principal_digest 64 lowercase hex characters | FR-M05-005 | reject invalid value | DB-TC-012 |
| C0171 | idempotency_records | client_uuid | NN | required | FR-M05-005 | reject omission | DB-TC-012 |
| C0172 | idempotency_records | fingerprint | NN | required | FR-M05-005 | reject omission | DB-TC-012 |
| C0173 | idempotency_records | fingerprint | CHECK | fingerprint 64 lowercase hex characters | FR-M05-005 | reject invalid value | DB-TC-012 |
| C0174 | idempotency_records | result_id | FK | reports.id | FR-M05-005 | reject orphan or protected removal | DB-TC-012 |
| C0175 | idempotency_records | expires_at | NN | required | FR-M05-005 | reject omission | DB-TC-012 |
| C0176 | idempotency_records | expires_at, created_at | CHECK | expiry after creation | FR-M05-005 | reject invalid value | DB-TC-012 |
| C0177 | idempotency_records | state | NN | required | FR-M05-005 | reject omission | DB-TC-012 |
| C0179 | idempotency_records | state | CHECK | one of processing, complete, failed | FR-M05-005 | reject invalid value | DB-TC-012 |
| C0180 | idempotency_records | version | NN | required | FR-M05-005 | reject omission | DB-TC-012 |
| C0181 | idempotency_records | version | CHECK | version > 0 | FR-M05-005 | reject invalid value | DB-TC-012 |
| C0182 | idempotency_records | org_id, operation, principal_digest, client_uuid | UNIQUE | distinct combination | FR-M05-005 | rollback conflict and compare replay | DB-TC-012 |
| C0183 | idempotency_records | state, result_id | CHECK | result present exactly when complete | FR-M05-005 | reject invalid value | DB-TC-012 |
| C0184 | ai_jobs | id | PK | unique non-null identity | FR-M06-006 | reject invalid identity | DB-TC-013 |
| C0185 | ai_jobs | created_at | NN | required | FR-M06-006 | reject omission | DB-TC-013 |
| C0186 | ai_jobs | org_id | FK | organizations.id | FR-M06-006 | reject orphan or protected removal | DB-TC-013 |
| C0187 | ai_jobs | org_id | NN | required | FR-M06-006 | reject omission | DB-TC-013 |
| C0188 | ai_jobs | report_id | FK | reports.id | FR-M06-006 | reject orphan or protected removal | DB-TC-013 |
| C0189 | ai_jobs | report_id | NN | required | FR-M06-006 | reject omission | DB-TC-013 |
| C0190 | ai_jobs | attachment_id | FK | attachments.id | FR-M06-006 | reject orphan or protected removal | DB-TC-013 |
| C0191 | ai_jobs | task | NN | required | FR-M06-006 | reject omission | DB-TC-013 |
| C0192 | ai_jobs | task | CHECK | task trimmed length > 0 | FR-M06-006 | reject invalid value | DB-TC-013 |
| C0193 | ai_jobs | provider | NN | required | FR-M06-006 | reject omission | DB-TC-013 |
| C0194 | ai_jobs | provider | CHECK | provider trimmed length > 0 | FR-M06-006 | reject invalid value | DB-TC-013 |
| C0195 | ai_jobs | provider_version | CHECK | provider_version trimmed length > 0 | FR-M06-006 | reject invalid value | DB-TC-013 |
| C0196 | ai_jobs | model_version | CHECK | model_version trimmed length > 0 | FR-M06-006 | reject invalid value | DB-TC-013 |
| C0197 | ai_jobs | failure_code | CHECK | failure_code trimmed length > 0 | FR-M06-006 | reject invalid value | DB-TC-013 |
| C0198 | ai_jobs | state | NN | required | FR-M06-006 | reject omission | DB-TC-013 |
| C0200 | ai_jobs | state | CHECK | one of queued, running, disabled, succeeded, failed | FR-M06-006 | reject invalid value | DB-TC-013 |
| C0201 | ai_jobs | version | NN | required | FR-M06-006 | reject omission | DB-TC-013 |
| C0202 | ai_jobs | version | CHECK | version > 0 | FR-M06-006 | reject invalid value | DB-TC-013 |
| C0203 | ai_suggestions | id | PK | unique non-null identity | FR-M06-005 | reject invalid identity | DB-TC-014 |
| C0204 | ai_suggestions | created_at | NN | required | FR-M06-005 | reject omission | DB-TC-014 |
| C0205 | ai_suggestions | org_id | FK | organizations.id | FR-M06-005 | reject orphan or protected removal | DB-TC-014 |
| C0206 | ai_suggestions | org_id | NN | required | FR-M06-005 | reject omission | DB-TC-014 |
| C0207 | ai_suggestions | job_id | FK | ai_jobs.id | FR-M06-005 | reject orphan or protected removal | DB-TC-014 |
| C0208 | ai_suggestions | job_id | NN | required | FR-M06-005 | reject omission | DB-TC-014 |
| C0209 | ai_suggestions | source_locator | NN | required | FR-M06-005 | reject omission | DB-TC-014 |
| C0210 | ai_suggestions | source_locator | CHECK | source_locator trimmed length > 0 | FR-M06-005 | reject invalid value | DB-TC-014 |
| C0211 | ai_suggestions | suggestion | NN | required | FR-M06-005 | reject omission | DB-TC-014 |
| C0212 | ai_suggestions | suggestion | CHECK | suggestion trimmed length > 0 | FR-M06-005 | reject invalid value | DB-TC-014 |
| C0213 | ai_suggestions | reviewer_id | FK | users.id | FR-M06-005 | reject orphan or protected removal | DB-TC-014 |
| C0214 | ai_suggestions | state | NN | required | FR-M06-005 | reject omission | DB-TC-014 |
| C0216 | ai_suggestions | state | CHECK | one of pending, accepted, rejected | FR-M06-005 | reject invalid value | DB-TC-014 |
| C0217 | ai_suggestions | version | NN | required | FR-M06-005 | reject omission | DB-TC-014 |
| C0218 | ai_suggestions | version | CHECK | version > 0 | FR-M06-005 | reject invalid value | DB-TC-014 |
| C0219 | ai_suggestions | state, reviewer_id, reviewed_at | CHECK | both review fields present exactly when no longer pending | FR-M06-005 | reject invalid value | DB-TC-014 |
| C0220 | incidents | id | PK | unique non-null identity | FR-M07-001 | reject invalid identity | DB-TC-015 |
| C0221 | incidents | created_at | NN | required | FR-M07-001 | reject omission | DB-TC-015 |
| C0222 | incidents | org_id | FK | organizations.id | FR-M07-001 | reject orphan or protected removal | DB-TC-015 |
| C0223 | incidents | org_id | NN | required | FR-M07-001 | reject omission | DB-TC-015 |
| C0224 | incidents | opened_by | FK | users.id | FR-M07-001 | reject orphan or protected removal | DB-TC-015 |
| C0225 | incidents | opened_by | NN | required | FR-M07-001 | reject omission | DB-TC-015 |
| C0226 | incidents | resolution_id | FK | location_resolutions.id | FR-M07-001 | reject orphan or protected removal | DB-TC-015 |
| C0227 | incidents | state | NN | required | FR-M07-001 | reject omission | DB-TC-015 |
| C0229 | incidents | state | CHECK | one of new, under_review, cancelled, verified, dismissed, coordinating, resolved, closed | FR-M07-001 | reject invalid value | DB-TC-015 |
| C0230 | incidents | version | NN | required | FR-M07-001 | reject omission | DB-TC-015 |
| C0231 | incidents | version | CHECK | version > 0 | FR-M07-001 | reject invalid value | DB-TC-015 |
| C0232 | incident_reports | id | PK | unique non-null identity | FR-M07-003 | reject invalid identity | DB-TC-016 |
| C0233 | incident_reports | created_at | NN | required | FR-M07-003 | reject omission | DB-TC-016 |
| C0234 | incident_reports | org_id | FK | organizations.id | FR-M07-003 | reject orphan or protected removal | DB-TC-016 |
| C0235 | incident_reports | org_id | NN | required | FR-M07-003 | reject omission | DB-TC-016 |
| C0236 | incident_reports | incident_id | FK | incidents.id | FR-M07-003 | reject orphan or protected removal | DB-TC-016 |
| C0237 | incident_reports | incident_id | NN | required | FR-M07-003 | reject omission | DB-TC-016 |
| C0238 | incident_reports | report_id | FK | reports.id | FR-M07-003 | reject orphan or protected removal | DB-TC-016 |
| C0239 | incident_reports | report_id | NN | required | FR-M07-003 | reject omission | DB-TC-016 |
| C0240 | incident_reports | linked_by | FK | users.id | FR-M07-003 | reject orphan or protected removal | DB-TC-016 |
| C0241 | incident_reports | linked_by | NN | required | FR-M07-003 | reject omission | DB-TC-016 |
| C0242 | incident_reports | reason | NN | required | FR-M07-003 | reject omission | DB-TC-016 |
| C0243 | incident_reports | reason | CHECK | reason trimmed length > 0 | FR-M07-003 | reject invalid value | DB-TC-016 |
| C0244 | incident_reports | unlinked_by | FK | users.id | FR-M07-003 | reject orphan or protected removal | DB-TC-016 |
| C0245 | incident_reports | unlink_reason | CHECK | unlink_reason trimmed length > 0 | FR-M07-003 | reject invalid value | DB-TC-016 |
| C0246 | incident_reports | version | NN | required | FR-M07-003 | reject omission | DB-TC-016 |
| C0247 | incident_reports | version | CHECK | version > 0 | FR-M07-003 | reject invalid value | DB-TC-016 |
| C0248 | incident_reports | report_id | PARTIAL UNIQUE | unlinked_at IS NULL | FR-M07-003 | rollback conflict and compare replay | DB-TC-016 |
| C0249 | incident_reports | unlinked_at, unlinked_by, unlink_reason | CHECK | all null or all present | FR-M07-003 | reject invalid value | DB-TC-016 |
| C0250 | match_candidates | id | PK | unique non-null identity | FR-M07-002 | reject invalid identity | DB-TC-017 |
| C0251 | match_candidates | created_at | NN | required | FR-M07-002 | reject omission | DB-TC-017 |
| C0252 | match_candidates | org_id | FK | organizations.id | FR-M07-002 | reject orphan or protected removal | DB-TC-017 |
| C0253 | match_candidates | org_id | NN | required | FR-M07-002 | reject omission | DB-TC-017 |
| C0254 | match_candidates | report_id | FK | reports.id | FR-M07-002 | reject orphan or protected removal | DB-TC-017 |
| C0255 | match_candidates | report_id | NN | required | FR-M07-002 | reject omission | DB-TC-017 |
| C0256 | match_candidates | incident_id | FK | incidents.id | FR-M07-002 | reject orphan or protected removal | DB-TC-017 |
| C0257 | match_candidates | incident_id | NN | required | FR-M07-002 | reject omission | DB-TC-017 |
| C0258 | match_candidates | basis | NN | required | FR-M07-002 | reject omission | DB-TC-017 |
| C0259 | match_candidates | basis | CHECK | basis trimmed length > 0 | FR-M07-002 | reject invalid value | DB-TC-017 |
| C0260 | match_candidates | method_version | NN | required | FR-M07-002 | reject omission | DB-TC-017 |
| C0261 | match_candidates | method_version | CHECK | method_version trimmed length > 0 | FR-M07-002 | reject invalid value | DB-TC-017 |
| C0262 | match_candidates | reviewer_id | FK | users.id | FR-M07-002 | reject orphan or protected removal | DB-TC-017 |
| C0263 | match_candidates | state | NN | required | FR-M07-002 | reject omission | DB-TC-017 |
| C0265 | match_candidates | state | CHECK | one of pending, accepted, rejected | FR-M07-002 | reject invalid value | DB-TC-017 |
| C0266 | match_candidates | version | NN | required | FR-M07-002 | reject omission | DB-TC-017 |
| C0267 | match_candidates | version | CHECK | version > 0 | FR-M07-002 | reject invalid value | DB-TC-017 |
| C0268 | match_candidates | incident_id, report_id | PARTIAL UNIQUE | state=pending | FR-M07-002 | rollback conflict and compare replay | DB-TC-017 |
| C0269 | incident_events | id | PK | unique non-null identity | FR-M07-007 | reject invalid identity | DB-TC-018 |
| C0270 | incident_events | created_at | NN | required | FR-M07-007 | reject omission | DB-TC-018 |
| C0271 | incident_events | org_id | FK | organizations.id | FR-M07-007 | reject orphan or protected removal | DB-TC-018 |
| C0272 | incident_events | org_id | NN | required | FR-M07-007 | reject omission | DB-TC-018 |
| C0273 | incident_events | incident_id | FK | incidents.id | FR-M07-007 | reject orphan or protected removal | DB-TC-018 |
| C0274 | incident_events | incident_id | NN | required | FR-M07-007 | reject omission | DB-TC-018 |
| C0275 | incident_events | sequence | NN | required | FR-M07-007 | reject omission | DB-TC-018 |
| C0276 | incident_events | sequence | CHECK | sequence > 0 | FR-M07-007 | reject invalid value | DB-TC-018 |
| C0277 | incident_events | event_type | NN | required | FR-M07-007 | reject omission | DB-TC-018 |
| C0278 | incident_events | event_type | CHECK | event_type trimmed length > 0 | FR-M07-007 | reject invalid value | DB-TC-018 |
| C0279 | incident_events | actor_id | FK | users.id | FR-M07-007 | reject orphan or protected removal | DB-TC-018 |
| C0280 | incident_events | actor_id | NN | required | FR-M07-007 | reject omission | DB-TC-018 |
| C0281 | incident_events | link_id | FK | incident_reports.id | FR-M07-007 | reject orphan or protected removal | DB-TC-018 |
| C0282 | incident_events | prior_state | CHECK | prior_state trimmed length > 0 | FR-M07-007 | reject invalid value | DB-TC-018 |
| C0283 | incident_events | next_state | CHECK | next_state trimmed length > 0 | FR-M07-007 | reject invalid value | DB-TC-018 |
| C0284 | incident_events | rationale | NN | required | FR-M07-007 | reject omission | DB-TC-018 |
| C0285 | incident_events | rationale | CHECK | rationale trimmed length > 0 | FR-M07-007 | reject invalid value | DB-TC-018 |
| C0286 | incident_events | incident_id, sequence | UNIQUE | distinct combination | FR-M07-007 | rollback conflict and compare replay | DB-TC-018 |
| C0287 | hazard_observations | id | PK | unique non-null identity | FR-M08-001 | reject invalid identity | DB-TC-019 |
| C0288 | hazard_observations | created_at | NN | required | FR-M08-001 | reject omission | DB-TC-019 |
| C0289 | hazard_observations | org_id | FK | organizations.id | FR-M08-001 | reject orphan or protected removal | DB-TC-019 |
| C0290 | hazard_observations | org_id | NN | required | FR-M08-001 | reject omission | DB-TC-019 |
| C0291 | hazard_observations | incident_id | FK | incidents.id | FR-M08-001 | reject orphan or protected removal | DB-TC-019 |
| C0292 | hazard_observations | incident_id | NN | required | FR-M08-001 | reject omission | DB-TC-019 |
| C0293 | hazard_observations | report_id | FK | reports.id | FR-M08-001 | reject orphan or protected removal | DB-TC-019 |
| C0294 | hazard_observations | observed_at | NN | required | FR-M08-001 | reject omission | DB-TC-019 |
| C0295 | hazard_observations | source | NN | required | FR-M08-001 | reject omission | DB-TC-019 |
| C0296 | hazard_observations | source | CHECK | source trimmed length > 0 | FR-M08-001 | reject invalid value | DB-TC-019 |
| C0297 | hazard_observations | statement | NN | required | FR-M08-001 | reject omission | DB-TC-019 |
| C0298 | hazard_observations | statement | CHECK | statement trimmed length > 0 | FR-M08-001 | reject invalid value | DB-TC-019 |
| C0299 | hazard_observations | supersedes_id | FK | hazard_observations.id | FR-M08-001 | reject orphan or protected removal | DB-TC-019 |
| C0300 | hazard_observations | reviewer_id | FK | users.id | FR-M08-001 | reject orphan or protected removal | DB-TC-019 |
| C0301 | hazard_observations | state | NN | required | FR-M08-001 | reject omission | DB-TC-019 |
| C0303 | hazard_observations | state | CHECK | one of reported, reviewed, disputed | FR-M08-001 | reject invalid value | DB-TC-019 |
| C0304 | hazard_observations | version | NN | required | FR-M08-001 | reject omission | DB-TC-019 |
| C0305 | hazard_observations | version | CHECK | version > 0 | FR-M08-001 | reject invalid value | DB-TC-019 |
| C0306 | victims | id | PK | unique non-null identity | FR-M09-001 | reject invalid identity | DB-TC-020 |
| C0307 | victims | created_at | NN | required | FR-M09-001 | reject omission | DB-TC-020 |
| C0308 | victims | org_id | FK | organizations.id | FR-M09-001 | reject orphan or protected removal | DB-TC-020 |
| C0309 | victims | org_id | NN | required | FR-M09-001 | reject omission | DB-TC-020 |
| C0310 | victims | incident_id | FK | incidents.id | FR-M09-001 | reject orphan or protected removal | DB-TC-020 |
| C0311 | victims | incident_id | NN | required | FR-M09-001 | reject omission | DB-TC-020 |
| C0312 | victims | alias | NN | required | FR-M09-001 | reject omission | DB-TC-020 |
| C0313 | victims | alias | CHECK | alias trimmed length > 0 | FR-M09-001 | reject invalid value | DB-TC-020 |
| C0314 | victims | incident_id, alias | UNIQUE | distinct combination | FR-M09-001 | rollback conflict and compare replay | DB-TC-020 |
| C0315 | victim_observations | id | PK | unique non-null identity | FR-M09-002 | reject invalid identity | DB-TC-021 |
| C0316 | victim_observations | created_at | NN | required | FR-M09-002 | reject omission | DB-TC-021 |
| C0317 | victim_observations | org_id | FK | organizations.id | FR-M09-002 | reject orphan or protected removal | DB-TC-021 |
| C0318 | victim_observations | org_id | NN | required | FR-M09-002 | reject omission | DB-TC-021 |
| C0319 | victim_observations | victim_id | FK | victims.id | FR-M09-002 | reject orphan or protected removal | DB-TC-021 |
| C0320 | victim_observations | victim_id | NN | required | FR-M09-002 | reject omission | DB-TC-021 |
| C0321 | victim_observations | observer_id | FK | users.id | FR-M09-002 | reject orphan or protected removal | DB-TC-021 |
| C0322 | victim_observations | observer_id | NN | required | FR-M09-002 | reject omission | DB-TC-021 |
| C0323 | victim_observations | observed_at | NN | required | FR-M09-002 | reject omission | DB-TC-021 |
| C0324 | victim_observations | observation | NN | required | FR-M09-002 | reject omission | DB-TC-021 |
| C0325 | victim_observations | observation | CHECK | observation trimmed length > 0 | FR-M09-002 | reject invalid value | DB-TC-021 |
| C0326 | guidance_articles | id | PK | unique non-null identity | FR-M10-001 | reject invalid identity | DB-TC-022 |
| C0327 | guidance_articles | created_at | NN | required | FR-M10-001 | reject omission | DB-TC-022 |
| C0328 | guidance_articles | topic | NN | required | FR-M10-001 | reject omission | DB-TC-022 |
| C0329 | guidance_articles | topic | CHECK | topic trimmed length > 0 | FR-M10-001 | reject invalid value | DB-TC-022 |
| C0330 | guidance_articles | org_id, topic | UNIQUE | distinct topic within an organization | FR-M10-001 | reject duplicate article topic in scope | DB-TC-022 |
| C0331 | guidance_versions | id | PK | unique non-null identity | FR-M10-003 | reject invalid identity | DB-TC-023 |
| C0332 | guidance_versions | created_at | NN | required | FR-M10-003 | reject omission | DB-TC-023 |
| C0333 | guidance_versions | article_id | FK | guidance_articles.id | FR-M10-003 | reject orphan or protected removal | DB-TC-023 |
| C0334 | guidance_versions | article_id | NN | required | FR-M10-003 | reject omission | DB-TC-023 |
| C0335 | guidance_versions | language | NN | required | FR-M10-003 | reject omission | DB-TC-023 |
| C0336 | guidance_versions | language | CHECK | language in en, ta | FR-M10-003 | reject invalid value | DB-TC-023 |
| C0337 | guidance_versions | revision | NN | required | FR-M10-003 | reject omission | DB-TC-023 |
| C0338 | guidance_versions | revision | CHECK | revision > 0 | FR-M10-003 | reject invalid value | DB-TC-023 |
| C0339 | guidance_versions | content | NN | required | FR-M10-003 | reject omission | DB-TC-023 |
| C0340 | guidance_versions | content | CHECK | content trimmed length > 0 | FR-M10-003 | reject invalid value | DB-TC-023 |
| C0341 | guidance_versions | approved_by | FK | users.id | FR-M10-003 | reject orphan or protected removal | DB-TC-023 |
| C0342 | guidance_versions | cache_allowed | NN | required | FR-M10-003 | reject omission | DB-TC-023 |
| C0343 | guidance_versions | state | NN | required | FR-M10-003 | reject omission | DB-TC-023 |
| C0345 | guidance_versions | state | CHECK | one of draft, approved, rejected, published, withdrawn | FR-M10-003 | reject invalid value | DB-TC-023 |
| C0346 | guidance_versions | version | NN | required | FR-M10-003 | reject omission | DB-TC-023 |
| C0347 | guidance_versions | version | CHECK | version > 0 | FR-M10-003 | reject invalid value | DB-TC-023 |
| C0348 | guidance_versions | article_id, language, revision | UNIQUE | distinct combination | FR-M10-003 | rollback conflict and compare replay | DB-TC-023 |
| C0349 | guidance_versions | article_id, language | PARTIAL UNIQUE | state=published | FR-M10-003 | rollback conflict and compare replay | DB-TC-023 |
| C0350 | guidance_versions | state, approved_by, approved_at | CHECK | approved and published require both review fields | FR-M10-003 | reject invalid value | DB-TC-023 |
| C0351 | volunteer_profiles | id | PK | unique non-null identity | FR-M11-003 | reject invalid identity | DB-TC-024 |
| C0352 | volunteer_profiles | created_at | NN | required | FR-M11-003 | reject omission | DB-TC-024 |
| C0353 | volunteer_profiles | org_id | FK | organizations.id | FR-M11-003 | reject orphan or protected removal | DB-TC-024 |
| C0354 | volunteer_profiles | org_id | NN | required | FR-M11-003 | reject omission | DB-TC-024 |
| C0355 | volunteer_profiles | user_id | FK | users.id | FR-M11-003 | reject orphan or protected removal | DB-TC-024 |
| C0356 | volunteer_profiles | user_id | NN | required | FR-M11-003 | reject omission | DB-TC-024 |
| C0357 | volunteer_profiles | adult_verified | NN | required | FR-M11-003 | reject omission | DB-TC-024 |
| C0358 | volunteer_profiles | available | NN | required | FR-M11-003 | reject omission | DB-TC-024 |
| C0359 | volunteer_profiles | reviewer_id | FK | users.id | FR-M11-003 | reject orphan or protected removal | DB-TC-024 |
| C0360 | volunteer_profiles | state | NN | required | FR-M11-003 | reject omission | DB-TC-024 |
| C0362 | volunteer_profiles | state | CHECK | one of pending, approved, rejected, suspended, expired | FR-M11-003 | reject invalid value | DB-TC-024 |
| C0363 | volunteer_profiles | version | NN | required | FR-M11-003 | reject omission | DB-TC-024 |
| C0364 | volunteer_profiles | version | CHECK | version > 0 | FR-M11-003 | reject invalid value | DB-TC-024 |
| C0365 | volunteer_profiles | org_id, user_id | UNIQUE | distinct combination | FR-M11-003 | rollback conflict and compare replay | DB-TC-024 |
| C0366 | volunteer_profiles | state, adult_verified, valid_until | CHECK | approved requires verified adult and expiry | FR-M11-003 | reject invalid value | DB-TC-024 |
| C0367 | qualifications | id | PK | unique non-null identity | FR-M11-002 | reject invalid identity | DB-TC-025 |
| C0368 | qualifications | created_at | NN | required | FR-M11-002 | reject omission | DB-TC-025 |
| C0369 | qualifications | org_id | FK | organizations.id | FR-M11-002 | reject orphan or protected removal | DB-TC-025 |
| C0370 | qualifications | org_id | NN | required | FR-M11-002 | reject omission | DB-TC-025 |
| C0371 | qualifications | profile_id | FK | volunteer_profiles.id | FR-M11-002 | reject orphan or protected removal | DB-TC-025 |
| C0372 | qualifications | profile_id | NN | required | FR-M11-002 | reject omission | DB-TC-025 |
| C0373 | qualifications | category | NN | required | FR-M11-002 | reject omission | DB-TC-025 |
| C0374 | qualifications | category | CHECK | category trimmed length > 0 | FR-M11-002 | reject invalid value | DB-TC-025 |
| C0375 | qualifications | verified_by | FK | users.id | FR-M11-002 | reject orphan or protected removal | DB-TC-025 |
| C0376 | qualifications | verified_by | NN | required | FR-M11-002 | reject omission | DB-TC-025 |
| C0377 | qualifications | verified_at | NN | required | FR-M11-002 | reject omission | DB-TC-025 |
| C0378 | qualifications | valid_until | NN | required | FR-M11-002 | reject omission | DB-TC-025 |
| C0379 | qualifications | valid_until, verified_at | CHECK | expiry follows verification | FR-M11-002 | reject invalid value | DB-TC-025 |
| C0380 | volunteer_tasks | id | PK | unique non-null identity | FR-M11-005 | reject invalid identity | DB-TC-026 |
| C0381 | volunteer_tasks | created_at | NN | required | FR-M11-005 | reject omission | DB-TC-026 |
| C0382 | volunteer_tasks | org_id | FK | organizations.id | FR-M11-005 | reject orphan or protected removal | DB-TC-026 |
| C0383 | volunteer_tasks | org_id | NN | required | FR-M11-005 | reject omission | DB-TC-026 |
| C0384 | volunteer_tasks | profile_id | FK | volunteer_profiles.id | FR-M11-005 | reject orphan or protected removal | DB-TC-026 |
| C0385 | volunteer_tasks | profile_id | NN | required | FR-M11-005 | reject omission | DB-TC-026 |
| C0386 | volunteer_tasks | incident_id | FK | incidents.id | FR-M11-005 | reject orphan or protected removal | DB-TC-026 |
| C0387 | volunteer_tasks | incident_id | NN | required | FR-M11-005 | reject omission | DB-TC-026 |
| C0388 | volunteer_tasks | decision_id | FK | dispatch_decisions.id | FR-M11-005 | reject orphan or protected removal | DB-TC-026 |
| C0389 | volunteer_tasks | decision_id | NN | required | FR-M11-005 | reject omission | DB-TC-026 |
| C0390 | volunteer_tasks | message_id | FK | messages.id | FR-M11-005 | reject orphan or protected removal | DB-TC-026 |
| C0391 | volunteer_tasks | assigned_by | FK | users.id | FR-M11-005 | reject orphan or protected removal | DB-TC-026 |
| C0392 | volunteer_tasks | assigned_by | NN | required | FR-M11-005 | reject omission | DB-TC-026 |
| C0393 | volunteer_tasks | state | NN | required | FR-M11-005 | reject omission | DB-TC-026 |
| C0395 | volunteer_tasks | state | CHECK | one of assigned, acknowledged, cancelled, completed | FR-M11-005 | reject invalid value | DB-TC-026 |
| C0396 | volunteer_tasks | version | NN | required | FR-M11-005 | reject omission | DB-TC-026 |
| C0397 | volunteer_tasks | version | CHECK | version > 0 | FR-M11-005 | reject invalid value | DB-TC-026 |
| C0398 | dispatch_decisions | id | PK | unique non-null identity | FR-M12-008 | reject invalid identity | DB-TC-027 |
| C0399 | dispatch_decisions | created_at | NN | required | FR-M12-008 | reject omission | DB-TC-027 |
| C0400 | dispatch_decisions | org_id | FK | organizations.id | FR-M12-008 | reject orphan or protected removal | DB-TC-027 |
| C0401 | dispatch_decisions | org_id | NN | required | FR-M12-008 | reject omission | DB-TC-027 |
| C0402 | dispatch_decisions | incident_id | FK | incidents.id | FR-M12-008 | reject orphan or protected removal | DB-TC-027 |
| C0403 | dispatch_decisions | incident_id | NN | required | FR-M12-008 | reject omission | DB-TC-027 |
| C0404 | dispatch_decisions | actor_id | FK | users.id | FR-M12-008 | reject orphan or protected removal | DB-TC-027 |
| C0405 | dispatch_decisions | actor_id | NN | required | FR-M12-008 | reject omission | DB-TC-027 |
| C0406 | dispatch_decisions | decision | NN | required | FR-M12-008 | reject omission | DB-TC-027 |
| C0407 | dispatch_decisions | decision | CHECK | decision trimmed length > 0 | FR-M12-008 | reject invalid value | DB-TC-027 |
| C0408 | dispatch_decisions | rationale | NN | required | FR-M12-008 | reject omission | DB-TC-027 |
| C0409 | dispatch_decisions | rationale | CHECK | rationale trimmed length > 0 | FR-M12-008 | reject invalid value | DB-TC-027 |
| C0410 | dispatch_decisions | operation_id | NN | required | FR-M12-008 | reject omission | DB-TC-027 |
| C0411 | dispatch_decisions | org_id, operation_id | UNIQUE | distinct combination | FR-M12-008 | rollback conflict and compare replay | DB-TC-027 |
| C0412 | resources | id | PK | unique non-null identity | FR-M13-002 | reject invalid identity | DB-TC-028 |
| C0413 | resources | created_at | NN | required | FR-M13-002 | reject omission | DB-TC-028 |
| C0414 | resources | org_id | FK | organizations.id | FR-M13-002 | reject orphan or protected removal | DB-TC-028 |
| C0415 | resources | org_id | NN | required | FR-M13-002 | reject omission | DB-TC-028 |
| C0416 | resources | code | NN | required | FR-M13-002 | reject omission | DB-TC-028 |
| C0417 | resources | code | CHECK | code trimmed length > 0 | FR-M13-002 | reject invalid value | DB-TC-028 |
| C0418 | resources | category | NN | required | FR-M13-002 | reject omission | DB-TC-028 |
| C0419 | resources | category | CHECK | category trimmed length > 0 | FR-M13-002 | reject invalid value | DB-TC-028 |
| C0420 | resources | state | NN | required | FR-M13-002 | reject omission | DB-TC-028 |
| C0422 | resources | state | CHECK | one of available, offline | FR-M13-002 | reject invalid value | DB-TC-028 |
| C0423 | resources | version | NN | required | FR-M13-002 | reject omission | DB-TC-028 |
| C0424 | resources | version | CHECK | version > 0 | FR-M13-002 | reject invalid value | DB-TC-028 |
| C0425 | resources | org_id, code | UNIQUE | distinct combination | FR-M13-002 | rollback conflict and compare replay | DB-TC-028 |
| C0426 | resource_status_events | id | PK | unique non-null identity | FR-M13-007 | reject invalid identity | DB-TC-029 |
| C0427 | resource_status_events | created_at | NN | required | FR-M13-007 | reject omission | DB-TC-029 |
| C0428 | resource_status_events | org_id | FK | organizations.id | FR-M13-007 | reject orphan or protected removal | DB-TC-029 |
| C0429 | resource_status_events | org_id | NN | required | FR-M13-007 | reject omission | DB-TC-029 |
| C0430 | resource_status_events | resource_id | FK | resources.id | FR-M13-007 | reject orphan or protected removal | DB-TC-029 |
| C0431 | resource_status_events | resource_id | NN | required | FR-M13-007 | reject omission | DB-TC-029 |
| C0432 | resource_status_events | assignment_id | FK | assignments.id | FR-M13-007 | reject orphan or protected removal | DB-TC-029 |
| C0433 | resource_status_events | actor_id | FK | users.id | FR-M13-007 | reject orphan or protected removal | DB-TC-029 |
| C0434 | resource_status_events | actor_id | NN | required | FR-M13-007 | reject omission | DB-TC-029 |
| C0435 | resource_status_events | sequence | NN | required | FR-M13-007 | reject omission | DB-TC-029 |
| C0436 | resource_status_events | sequence | CHECK | sequence > 0 | FR-M13-007 | reject invalid value | DB-TC-029 |
| C0437 | resource_status_events | prior_state | CHECK | prior_state trimmed length > 0 | FR-M13-007 | reject invalid value | DB-TC-029 |
| C0438 | resource_status_events | next_state | NN | required | FR-M13-007 | reject omission | DB-TC-029 |
| C0439 | resource_status_events | next_state | CHECK | next_state trimmed length > 0 | FR-M13-007 | reject invalid value | DB-TC-029 |
| C0440 | resource_status_events | reason | NN | required | FR-M13-007 | reject omission | DB-TC-029 |
| C0441 | resource_status_events | reason | CHECK | reason trimmed length > 0 | FR-M13-007 | reject invalid value | DB-TC-029 |
| C0442 | resource_status_events | resource_id, sequence | UNIQUE | distinct combination | FR-M13-007 | rollback conflict and compare replay | DB-TC-029 |
| C0443 | assignments | id | PK | unique non-null identity | FR-M13-006 | reject invalid identity | DB-TC-030 |
| C0444 | assignments | created_at | NN | required | FR-M13-006 | reject omission | DB-TC-030 |
| C0445 | assignments | org_id | FK | organizations.id | FR-M13-006 | reject orphan or protected removal | DB-TC-030 |
| C0446 | assignments | org_id | NN | required | FR-M13-006 | reject omission | DB-TC-030 |
| C0447 | assignments | resource_id | FK | resources.id | FR-M13-006 | reject orphan or protected removal | DB-TC-030 |
| C0448 | assignments | resource_id | NN | required | FR-M13-006 | reject omission | DB-TC-030 |
| C0449 | assignments | decision_id | FK | dispatch_decisions.id | FR-M13-006 | reject orphan or protected removal | DB-TC-030 |
| C0450 | assignments | decision_id | NN | required | FR-M13-006 | reject omission | DB-TC-030 |
| C0451 | assignments | assigned_by | FK | users.id | FR-M13-006 | reject orphan or protected removal | DB-TC-030 |
| C0452 | assignments | assigned_by | NN | required | FR-M13-006 | reject omission | DB-TC-030 |
| C0453 | assignments | accepted_by | FK | users.id | FR-M13-006 | reject orphan or protected removal | DB-TC-030 |
| C0454 | assignments | state | NN | required | FR-M13-006 | reject omission | DB-TC-030 |
| C0456 | assignments | state | CHECK | one of proposed, reserved, cancelled, accepted, declined, active, completed | FR-M13-006 | reject invalid value | DB-TC-030 |
| C0457 | assignments | version | NN | required | FR-M13-006 | reject omission | DB-TC-030 |
| C0458 | assignments | version | CHECK | version > 0 | FR-M13-006 | reject invalid value | DB-TC-030 |
| C0459 | assignments | resource_id | PARTIAL UNIQUE | state IN (reserved,accepted,active) | FR-M13-006 | rollback conflict and compare replay | DB-TC-030 |
| C0460 | assignments | state, accepted_at, accepted_by | CHECK | accepted, active or completed requires acceptance actor and time | FR-M13-006 | reject invalid value | DB-TC-030 |
| C0461 | hospitals | id | PK | unique non-null identity | FR-M14-001 | reject invalid identity | DB-TC-031 |
| C0462 | hospitals | created_at | NN | required | FR-M14-001 | reject omission | DB-TC-031 |
| C0463 | hospitals | org_id | FK | organizations.id | FR-M14-001 | reject orphan or protected removal | DB-TC-031 |
| C0464 | hospitals | org_id | NN | required | FR-M14-001 | reject omission | DB-TC-031 |
| C0465 | hospitals | code | NN | required | FR-M14-001 | reject omission | DB-TC-031 |
| C0466 | hospitals | code | CHECK | code trimmed length > 0 | FR-M14-001 | reject invalid value | DB-TC-031 |
| C0467 | hospitals | label | NN | required | FR-M14-001 | reject omission | DB-TC-031 |
| C0468 | hospitals | label | CHECK | label trimmed length > 0 | FR-M14-001 | reject invalid value | DB-TC-031 |
| C0469 | hospitals | version | NN | required | FR-M14-001 | reject omission | DB-TC-031 |
| C0470 | hospitals | version | CHECK | version > 0 | FR-M14-001 | reject invalid value | DB-TC-031 |
| C0471 | hospitals | org_id, code | UNIQUE | distinct combination | FR-M14-001 | rollback conflict and compare replay | DB-TC-031 |
| C0472 | hospital_capabilities | id | PK | unique non-null identity | FR-M14-002 | reject invalid identity | DB-TC-032 |
| C0473 | hospital_capabilities | created_at | NN | required | FR-M14-002 | reject omission | DB-TC-032 |
| C0474 | hospital_capabilities | org_id | FK | organizations.id | FR-M14-002 | reject orphan or protected removal | DB-TC-032 |
| C0475 | hospital_capabilities | org_id | NN | required | FR-M14-002 | reject omission | DB-TC-032 |
| C0476 | hospital_capabilities | hospital_id | FK | hospitals.id | FR-M14-002 | reject orphan or protected removal | DB-TC-032 |
| C0477 | hospital_capabilities | hospital_id | NN | required | FR-M14-002 | reject omission | DB-TC-032 |
| C0478 | hospital_capabilities | capability | NN | required | FR-M14-002 | reject omission | DB-TC-032 |
| C0479 | hospital_capabilities | capability | CHECK | capability trimmed length > 0 | FR-M14-002 | reject invalid value | DB-TC-032 |
| C0480 | hospital_capabilities | hospital_id, capability | UNIQUE | distinct combination | FR-M14-002 | rollback conflict and compare replay | DB-TC-032 |
| C0481 | readiness_snapshots | id | PK | unique non-null identity | FR-M14-004 | reject invalid identity | DB-TC-033 |
| C0482 | readiness_snapshots | created_at | NN | required | FR-M14-004 | reject omission | DB-TC-033 |
| C0483 | readiness_snapshots | org_id | FK | organizations.id | FR-M14-004 | reject orphan or protected removal | DB-TC-033 |
| C0484 | readiness_snapshots | org_id | NN | required | FR-M14-004 | reject omission | DB-TC-033 |
| C0485 | readiness_snapshots | hospital_id | FK | hospitals.id | FR-M14-004 | reject orphan or protected removal | DB-TC-033 |
| C0486 | readiness_snapshots | hospital_id | NN | required | FR-M14-004 | reject omission | DB-TC-033 |
| C0487 | readiness_snapshots | observed_at | NN | required | FR-M14-004 | reject omission | DB-TC-033 |
| C0488 | readiness_snapshots | available_count | CHECK | available_count >= 0 | FR-M14-004 | reject invalid value | DB-TC-033 |
| C0489 | readiness_snapshots | recorded_by | FK | users.id | FR-M14-004 | reject orphan or protected removal | DB-TC-033 |
| C0490 | readiness_snapshots | recorded_by | NN | required | FR-M14-004 | reject omission | DB-TC-033 |
| C0491 | handovers | id | PK | unique non-null identity | FR-M15-001 | reject invalid identity | DB-TC-034 |
| C0492 | handovers | created_at | NN | required | FR-M15-001 | reject omission | DB-TC-034 |
| C0493 | handovers | org_id | FK | organizations.id | FR-M15-001 | reject orphan or protected removal | DB-TC-034 |
| C0494 | handovers | org_id | NN | required | FR-M15-001 | reject omission | DB-TC-034 |
| C0495 | handovers | victim_id | FK | victims.id | FR-M15-001 | reject orphan or protected removal | DB-TC-034 |
| C0496 | handovers | victim_id | NN | required | FR-M15-001 | reject omission | DB-TC-034 |
| C0497 | handovers | assignment_id | FK | assignments.id | FR-M15-001 | reject orphan or protected removal | DB-TC-034 |
| C0498 | handovers | assignment_id | NN | required | FR-M15-001 | reject omission | DB-TC-034 |
| C0499 | handovers | hospital_id | FK | hospitals.id | FR-M15-001 | reject orphan or protected removal | DB-TC-034 |
| C0500 | handovers | hospital_id | NN | required | FR-M15-001 | reject omission | DB-TC-034 |
| C0501 | handovers | created_by | FK | users.id | FR-M15-001 | reject orphan or protected removal | DB-TC-034 |
| C0502 | handovers | created_by | NN | required | FR-M15-001 | reject omission | DB-TC-034 |
| C0503 | handovers | state | NN | required | FR-M15-001 | reject omission | DB-TC-034 |
| C0505 | handovers | state | CHECK | one of draft, sent, cancelled, acknowledged, amended | FR-M15-001 | reject invalid value | DB-TC-034 |
| C0506 | handovers | version | NN | required | FR-M15-001 | reject omission | DB-TC-034 |
| C0507 | handovers | version | CHECK | version > 0 | FR-M15-001 | reject invalid value | DB-TC-034 |
| C0508 | handover_versions | id | PK | unique non-null identity | FR-M15-005 | reject invalid identity | DB-TC-035 |
| C0509 | handover_versions | created_at | NN | required | FR-M15-005 | reject omission | DB-TC-035 |
| C0510 | handover_versions | org_id | FK | organizations.id | FR-M15-005 | reject orphan or protected removal | DB-TC-035 |
| C0511 | handover_versions | org_id | NN | required | FR-M15-005 | reject omission | DB-TC-035 |
| C0512 | handover_versions | handover_id | FK | handovers.id | FR-M15-005 | reject orphan or protected removal | DB-TC-035 |
| C0513 | handover_versions | handover_id | NN | required | FR-M15-005 | reject omission | DB-TC-035 |
| C0514 | handover_versions | revision | NN | required | FR-M15-005 | reject omission | DB-TC-035 |
| C0515 | handover_versions | revision | CHECK | revision > 0 | FR-M15-005 | reject invalid value | DB-TC-035 |
| C0516 | handover_versions | author_id | FK | users.id | FR-M15-005 | reject orphan or protected removal | DB-TC-035 |
| C0517 | handover_versions | author_id | NN | required | FR-M15-005 | reject omission | DB-TC-035 |
| C0518 | handover_versions | observation_id | FK | victim_observations.id | FR-M15-005 | reject orphan or protected removal | DB-TC-035 |
| C0519 | handover_versions | summary | NN | required | FR-M15-005 | reject omission | DB-TC-035 |
| C0520 | handover_versions | summary | CHECK | summary trimmed length > 0 | FR-M15-005 | reject invalid value | DB-TC-035 |
| C0521 | handover_versions | message_id | FK | messages.id | FR-M15-005 | reject orphan or protected removal | DB-TC-035 |
| C0522 | handover_versions | version | NN | required | FR-M15-005 | reject omission | DB-TC-035 |
| C0523 | handover_versions | version | CHECK | version > 0 | FR-M15-005 | reject invalid value | DB-TC-035 |
| C0524 | handover_versions | handover_id, revision | UNIQUE | distinct combination | FR-M15-005 | rollback conflict and compare replay | DB-TC-035 |
| C0525 | handover_versions | message_id | UNIQUE | distinct combination | FR-M15-005 | rollback conflict and compare replay | DB-TC-035 |
| C0526 | handover_acknowledgements | id | PK | unique non-null identity | FR-M15-006 | reject invalid identity | DB-TC-036 |
| C0527 | handover_acknowledgements | created_at | NN | required | FR-M15-006 | reject omission | DB-TC-036 |
| C0528 | handover_acknowledgements | org_id | FK | organizations.id | FR-M15-006 | reject orphan or protected removal | DB-TC-036 |
| C0529 | handover_acknowledgements | org_id | NN | required | FR-M15-006 | reject omission | DB-TC-036 |
| C0530 | handover_acknowledgements | version_id | FK | handover_versions.id | FR-M15-006 | reject orphan or protected removal | DB-TC-036 |
| C0531 | handover_acknowledgements | version_id | NN | required | FR-M15-006 | reject omission | DB-TC-036 |
| C0532 | handover_acknowledgements | acknowledged_by | FK | users.id | FR-M15-006 | reject orphan or protected removal | DB-TC-036 |
| C0533 | handover_acknowledgements | acknowledged_by | NN | required | FR-M15-006 | reject omission | DB-TC-036 |
| C0534 | handover_acknowledgements | version_id | UNIQUE | distinct combination | FR-M15-006 | rollback conflict and compare replay | DB-TC-036 |
| C0535 | messages | id | PK | unique non-null identity | FR-M16-001 | reject invalid identity | DB-TC-037 |
| C0536 | messages | created_at | NN | required | FR-M16-001 | reject omission | DB-TC-037 |
| C0537 | messages | org_id | FK | organizations.id | FR-M16-001 | reject orphan or protected removal | DB-TC-037 |
| C0538 | messages | org_id | NN | required | FR-M16-001 | reject omission | DB-TC-037 |
| C0539 | messages | incident_id | FK | incidents.id | FR-M16-001 | reject orphan or protected removal | DB-TC-037 |
| C0540 | messages | incident_id | NN | required | FR-M16-001 | reject omission | DB-TC-037 |
| C0541 | messages | recipient_id | FK | memberships.id | FR-M16-001 | reject orphan or protected removal | DB-TC-037 |
| C0542 | messages | recipient_id | NN | required | FR-M16-001 | reject omission | DB-TC-037 |
| C0543 | messages | source_event_id | FK | outbox_events.id | FR-M16-001 | reject orphan or protected removal | DB-TC-037 |
| C0544 | messages | source_event_id | NN | required | FR-M16-001 | reject omission | DB-TC-037 |
| C0545 | messages | template | NN | required | FR-M16-001 | reject omission | DB-TC-037 |
| C0546 | messages | template | CHECK | template trimmed length > 0 | FR-M16-001 | reject invalid value | DB-TC-037 |
| C0547 | messages | state | NN | required | FR-M16-001 | reject omission | DB-TC-037 |
| C0549 | messages | state | CHECK | one of queued, sent, failed, delivered, acknowledged | FR-M16-001 | reject invalid value | DB-TC-037 |
| C0550 | messages | version | NN | required | FR-M16-001 | reject omission | DB-TC-037 |
| C0551 | messages | version | CHECK | version > 0 | FR-M16-001 | reject invalid value | DB-TC-037 |
| C0552 | messages | source_event_id, recipient_id | UNIQUE | distinct combination | FR-M16-001 | rollback conflict and compare replay | DB-TC-037 |
| C0553 | delivery_attempts | id | PK | unique non-null identity | FR-M16-003 | reject invalid identity | DB-TC-038 |
| C0554 | delivery_attempts | created_at | NN | required | FR-M16-003 | reject omission | DB-TC-038 |
| C0555 | delivery_attempts | org_id | FK | organizations.id | FR-M16-003 | reject orphan or protected removal | DB-TC-038 |
| C0556 | delivery_attempts | org_id | NN | required | FR-M16-003 | reject omission | DB-TC-038 |
| C0557 | delivery_attempts | message_id | FK | messages.id | FR-M16-003 | reject orphan or protected removal | DB-TC-038 |
| C0558 | delivery_attempts | message_id | NN | required | FR-M16-003 | reject omission | DB-TC-038 |
| C0559 | delivery_attempts | attempt | NN | required | FR-M16-003 | reject omission | DB-TC-038 |
| C0560 | delivery_attempts | attempt | CHECK | attempt > 0 | FR-M16-003 | reject invalid value | DB-TC-038 |
| C0561 | delivery_attempts | outcome | NN | required | FR-M16-003 | reject omission | DB-TC-038 |
| C0562 | delivery_attempts | outcome | CHECK | outcome trimmed length > 0 | FR-M16-003 | reject invalid value | DB-TC-038 |
| C0563 | delivery_attempts | error_code | CHECK | error_code trimmed length > 0 | FR-M16-003 | reject invalid value | DB-TC-038 |
| C0564 | delivery_attempts | message_id, attempt | UNIQUE | distinct combination | FR-M16-003 | rollback conflict and compare replay | DB-TC-038 |
| C0565 | message_acknowledgements | id | PK | unique non-null identity | FR-M16-004 | reject invalid identity | DB-TC-039 |
| C0566 | message_acknowledgements | created_at | NN | required | FR-M16-004 | reject omission | DB-TC-039 |
| C0567 | message_acknowledgements | org_id | FK | organizations.id | FR-M16-004 | reject orphan or protected removal | DB-TC-039 |
| C0568 | message_acknowledgements | org_id | NN | required | FR-M16-004 | reject omission | DB-TC-039 |
| C0569 | message_acknowledgements | message_id | FK | messages.id | FR-M16-004 | reject orphan or protected removal | DB-TC-039 |
| C0570 | message_acknowledgements | message_id | NN | required | FR-M16-004 | reject omission | DB-TC-039 |
| C0571 | message_acknowledgements | actor_id | FK | users.id | FR-M16-004 | reject orphan or protected removal | DB-TC-039 |
| C0572 | message_acknowledgements | actor_id | NN | required | FR-M16-004 | reject omission | DB-TC-039 |
| C0573 | message_acknowledgements | message_id | UNIQUE | distinct combination | FR-M16-004 | rollback conflict and compare replay | DB-TC-039 |
| C0574 | integration_configs | id | PK | unique non-null identity | FR-M17-004 | reject invalid identity | DB-TC-040 |
| C0575 | integration_configs | created_at | NN | required | FR-M17-004 | reject omission | DB-TC-040 |
| C0576 | integration_configs | org_id | FK | organizations.id | FR-M17-004 | reject orphan or protected removal | DB-TC-040 |
| C0577 | integration_configs | org_id | NN | required | FR-M17-004 | reject omission | DB-TC-040 |
| C0578 | integration_configs | adapter | NN | required | FR-M17-004 | reject omission | DB-TC-040 |
| C0579 | integration_configs | adapter | CHECK | adapter trimmed length > 0 | FR-M17-004 | reject invalid value | DB-TC-040 |
| C0580 | integration_configs | mode | NN | required | FR-M17-004 | reject omission | DB-TC-040 |
| C0581 | integration_configs | mode | CHECK | mode trimmed length > 0 | FR-M17-004 | reject invalid value | DB-TC-040 |
| C0582 | integration_configs | enabled | NN | required | FR-M17-004 | reject omission | DB-TC-040 |
| C0583 | integration_configs | version | NN | required | FR-M17-004 | reject omission | DB-TC-040 |
| C0584 | integration_configs | version | CHECK | version > 0 | FR-M17-004 | reject invalid value | DB-TC-040 |
| C0585 | integration_configs | org_id, adapter | UNIQUE | distinct combination | FR-M17-004 | rollback conflict and compare replay | DB-TC-040 |
| C0586 | integration_configs | mode | CHECK | mock only | FR-M17-004 | reject invalid value | DB-TC-040 |
| C0587 | external_references | id | PK | unique non-null identity | FR-M17-005 | reject invalid identity | DB-TC-041 |
| C0588 | external_references | created_at | NN | required | FR-M17-005 | reject omission | DB-TC-041 |
| C0589 | external_references | org_id | FK | organizations.id | FR-M17-005 | reject orphan or protected removal | DB-TC-041 |
| C0590 | external_references | org_id | NN | required | FR-M17-005 | reject omission | DB-TC-041 |
| C0591 | external_references | config_id | FK | integration_configs.id | FR-M17-005 | reject orphan or protected removal | DB-TC-041 |
| C0592 | external_references | config_id | NN | required | FR-M17-005 | reject omission | DB-TC-041 |
| C0593 | external_references | mock_key | NN | required | FR-M17-005 | reject omission | DB-TC-041 |
| C0594 | external_references | mock_key | CHECK | mock_key trimmed length > 0 | FR-M17-005 | reject invalid value | DB-TC-041 |
| C0595 | external_references | resource_id | FK | resources.id | FR-M17-005 | reject orphan or protected removal | DB-TC-041 |
| C0596 | external_references | hospital_id | FK | hospitals.id | FR-M17-005 | reject orphan or protected removal | DB-TC-041 |
| C0597 | external_references | config_id, mock_key | UNIQUE | distinct combination | FR-M17-005 | rollback conflict and compare replay | DB-TC-041 |
| C0598 | external_references | resource_id, hospital_id | CHECK | exactly one target present | FR-M17-005 | reject invalid value | DB-TC-041 |
| C0599 | integration_attempts | id | PK | unique non-null identity | FR-M17-006 | reject invalid identity | DB-TC-042 |
| C0600 | integration_attempts | created_at | NN | required | FR-M17-006 | reject omission | DB-TC-042 |
| C0601 | integration_attempts | org_id | FK | organizations.id | FR-M17-006 | reject orphan or protected removal | DB-TC-042 |
| C0602 | integration_attempts | org_id | NN | required | FR-M17-006 | reject omission | DB-TC-042 |
| C0603 | integration_attempts | config_id | FK | integration_configs.id | FR-M17-006 | reject orphan or protected removal | DB-TC-042 |
| C0604 | integration_attempts | config_id | NN | required | FR-M17-006 | reject omission | DB-TC-042 |
| C0605 | integration_attempts | reference_id | FK | external_references.id | FR-M17-006 | reject orphan or protected removal | DB-TC-042 |
| C0606 | integration_attempts | correlation_id | NN | required | FR-M17-006 | reject omission | DB-TC-042 |
| C0607 | integration_attempts | outcome | NN | required | FR-M17-006 | reject omission | DB-TC-042 |
| C0608 | integration_attempts | outcome | CHECK | outcome trimmed length > 0 | FR-M17-006 | reject invalid value | DB-TC-042 |
| C0609 | integration_attempts | failure_code | CHECK | failure_code trimmed length > 0 | FR-M17-006 | reject invalid value | DB-TC-042 |
| C0610 | simulation_runs | id | PK | unique non-null identity | FR-M19-002 | reject invalid identity | DB-TC-043 |
| C0611 | simulation_runs | created_at | NN | required | FR-M19-002 | reject omission | DB-TC-043 |
| C0612 | simulation_runs | org_id | FK | organizations.id | FR-M19-002 | reject orphan or protected removal | DB-TC-043 |
| C0613 | simulation_runs | org_id | NN | required | FR-M19-002 | reject omission | DB-TC-043 |
| C0614 | simulation_runs | scenario_id | FK | scenario_definitions.id | FR-M19-002 | reject orphan or protected removal | DB-TC-043 |
| C0615 | simulation_runs | scenario_id | NN | required | FR-M19-002 | reject omission | DB-TC-043 |
| C0616 | simulation_runs | operator_id | FK | users.id | FR-M19-002 | reject orphan or protected removal | DB-TC-043 |
| C0617 | simulation_runs | operator_id | NN | required | FR-M19-002 | reject omission | DB-TC-043 |
| C0618 | simulation_runs | seed | NN | required | FR-M19-002 | reject omission | DB-TC-043 |
| C0619 | simulation_runs | seed | CHECK | seed >= 0 | FR-M19-002 | reject invalid value | DB-TC-043 |
| C0620 | simulation_runs | environment | NN | required | FR-M19-002 | reject omission | DB-TC-043 |
| C0621 | simulation_runs | environment | CHECK | environment trimmed length > 0 | FR-M19-002 | reject invalid value | DB-TC-043 |
| C0622 | simulation_runs | state | NN | required | FR-M19-002 | reject omission | DB-TC-043 |
| C0624 | simulation_runs | state | CHECK | one of planned, running, aborted, completed | FR-M19-002 | reject invalid value | DB-TC-043 |
| C0625 | simulation_runs | version | NN | required | FR-M19-002 | reject omission | DB-TC-043 |
| C0626 | simulation_runs | version | CHECK | version > 0 | FR-M19-002 | reject invalid value | DB-TC-043 |
| C0627 | simulation_runs | environment | CHECK | simulation only | FR-M19-002 | reject invalid value | DB-TC-043 |
| C0628 | scenario_definitions | id | PK | unique non-null identity | FR-M19-001 | reject invalid identity | DB-TC-044 |
| C0629 | scenario_definitions | created_at | NN | required | FR-M19-001 | reject omission | DB-TC-044 |
| C0630 | scenario_definitions | org_id | FK | organizations.id | FR-M19-001 | reject orphan or protected removal | DB-TC-044 |
| C0631 | scenario_definitions | org_id | NN | required | FR-M19-001 | reject omission | DB-TC-044 |
| C0632 | scenario_definitions | code | NN | required | FR-M19-001 | reject omission | DB-TC-044 |
| C0633 | scenario_definitions | code | CHECK | code trimmed length > 0 | FR-M19-001 | reject invalid value | DB-TC-044 |
| C0634 | scenario_definitions | revision | NN | required | FR-M19-001 | reject omission | DB-TC-044 |
| C0635 | scenario_definitions | revision | CHECK | revision > 0 | FR-M19-001 | reject invalid value | DB-TC-044 |
| C0636 | scenario_definitions | fixture_digest | NN | required | FR-M19-001 | reject omission | DB-TC-044 |
| C0637 | scenario_definitions | fixture_digest | CHECK | fixture_digest 64 lowercase hex characters | FR-M19-001 | reject invalid value | DB-TC-044 |
| C0638 | scenario_definitions | recipe | NN | required | FR-M19-001 | reject omission | DB-TC-044 |
| C0639 | scenario_definitions | recipe | CHECK | recipe trimmed length > 0 | FR-M19-001 | reject invalid value | DB-TC-044 |
| C0640 | scenario_definitions | org_id, code, revision | UNIQUE | distinct combination | FR-M19-001 | rollback conflict and compare replay | DB-TC-044 |
| C0641 | simulation_results | id | PK | unique non-null identity | FR-M19-009 | reject invalid identity | DB-TC-045 |
| C0642 | simulation_results | created_at | NN | required | FR-M19-009 | reject omission | DB-TC-045 |
| C0643 | simulation_results | org_id | FK | organizations.id | FR-M19-009 | reject orphan or protected removal | DB-TC-045 |
| C0644 | simulation_results | org_id | NN | required | FR-M19-009 | reject omission | DB-TC-045 |
| C0645 | simulation_results | run_id | FK | simulation_runs.id | FR-M19-009 | reject orphan or protected removal | DB-TC-045 |
| C0646 | simulation_results | run_id | NN | required | FR-M19-009 | reject omission | DB-TC-045 |
| C0647 | simulation_results | checkpoint | NN | required | FR-M19-009 | reject omission | DB-TC-045 |
| C0648 | simulation_results | checkpoint | CHECK | checkpoint trimmed length > 0 | FR-M19-009 | reject invalid value | DB-TC-045 |
| C0649 | simulation_results | expected | NN | required | FR-M19-009 | reject omission | DB-TC-045 |
| C0650 | simulation_results | expected | CHECK | expected trimmed length > 0 | FR-M19-009 | reject invalid value | DB-TC-045 |
| C0651 | simulation_results | observed | NN | required | FR-M19-009 | reject omission | DB-TC-045 |
| C0652 | simulation_results | observed | CHECK | observed trimmed length > 0 | FR-M19-009 | reject invalid value | DB-TC-045 |
| C0653 | simulation_results | run_id, checkpoint | UNIQUE | distinct combination | FR-M19-009 | rollback conflict and compare replay | DB-TC-045 |
| C0654 | report_receipts | id | PK | unique non-null identity | FR-M03-010 | reject invalid identity | DB-TC-046 |
| C0655 | report_receipts | created_at | NN | required | FR-M03-010 | reject omission | DB-TC-046 |
| C0656 | report_receipts | org_id | FK | organizations.id | FR-M03-010 | reject orphan or protected removal | DB-TC-046 |
| C0657 | report_receipts | org_id | NN | required | FR-M03-010 | reject omission | DB-TC-046 |
| C0658 | report_receipts | report_id | FK | reports.id | FR-M03-010 | reject orphan or protected removal | DB-TC-046 |
| C0659 | report_receipts | report_id | NN | required | FR-M03-010 | reject omission | DB-TC-046 |
| C0660 | report_receipts | verifier | NN | required | FR-M03-010 | reject omission | DB-TC-046 |
| C0661 | report_receipts | verifier | CHECK | verifier 64 lowercase hex characters | FR-M03-010 | reject invalid value | DB-TC-046 |
| C0662 | report_receipts | expires_at | NN | required | FR-M03-010 | reject omission | DB-TC-046 |
| C0663 | report_receipts | expires_at, created_at | CHECK | expiry after creation | FR-M03-010 | reject invalid value | DB-TC-046 |
| C0664 | report_receipts | version | NN | required | FR-M03-010 | reject omission | DB-TC-046 |
| C0665 | report_receipts | version | CHECK | version > 0 | FR-M03-010 | reject invalid value | DB-TC-046 |
| C0666 | report_receipts | verifier | UNIQUE | distinct combination | FR-M03-010 | rollback conflict and compare replay | DB-TC-046 |
| C0667 | report_receipts | report_id | PARTIAL UNIQUE | revoked_at IS NULL | FR-M03-010 | rollback conflict and compare replay | DB-TC-046 |
| C0668 | consumer_receipts | id | PK | unique non-null identity | FR-M00-008 | reject invalid identity | DB-TC-047 |
| C0669 | consumer_receipts | created_at | NN | required | FR-M00-008 | reject omission | DB-TC-047 |
| C0670 | consumer_receipts | event_id | FK | outbox_events.id | FR-M00-008 | reject orphan or protected removal | DB-TC-047 |
| C0671 | consumer_receipts | event_id | NN | required | FR-M00-008 | reject omission | DB-TC-047 |
| C0672 | consumer_receipts | consumer | NN | required | FR-M00-008 | reject omission | DB-TC-047 |
| C0673 | consumer_receipts | consumer | CHECK | consumer trimmed length > 0 | FR-M00-008 | reject invalid value | DB-TC-047 |
| C0674 | consumer_receipts | event_id, consumer | UNIQUE | distinct combination | FR-M00-008 | rollback conflict and compare replay | DB-TC-047 |

## Enforcement beyond column checks

- Restrict ordinary runtime roles to insert and read on immutable evidence. For rows containing mutable fields, limit changes to the dictionary’s owner-authorized columns. Guard one-time closure and binding under a row lock. DB-TC-051 and DB-TC-060 cover overwrite and audit denial.
- A UUID FK proves existence only. Validate parent organization and every indirect path in a single owner transaction, including report-to-receipt, receipt-to-addendum, victim-to-incident, assignment-to-decision, observation-to-victim and recipient-to-hospital. Require protected actor context and consistent organization on both sides. Missing facility authority must deny confirmation. DB-TC-058 and DB-TC-059 cover invalid scope.
- Validate transition edges against the locked old state, rather than relying on state membership checks. DB-TC-056 and DB-TC-070 cover invalid jumps. Review provenance and the one-active-link predicate independently under DB-TC-053 and DB-TC-054.
- Coordinate ordering, human eligibility, time-dependent expiry, approved provider selection and credential proof need service checks. Never rely on a CHECK involving changing wall-clock time to keep a row current.

## E48 additions

| ID | Table | Columns | Type | Business rule | FR | Failure | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C0675 | hospital_access_grants | id | PK | unique non-null identity | FR-M14-005 | reject and roll back | DB-TC-073 |
| C0676 | hospital_access_grants | created_at | NN | required | FR-M14-005 | reject and roll back | DB-TC-073 |
| C0677 | hospital_access_grants | hospital_id | NN | required | FR-M14-005 | reject and roll back | DB-TC-073 |
| C0678 | hospital_access_grants | hospital_id | FK | hospitals.id | FR-M14-005 | reject and roll back | DB-TC-073 |
| C0679 | hospital_access_grants | membership_id | NN | required | FR-M14-005 | reject and roll back | DB-TC-073 |
| C0680 | hospital_access_grants | membership_id | FK | memberships.id | FR-M14-005 | reject and roll back | DB-TC-073 |
| C0681 | hospital_access_grants | granted_by_id | NN | required | FR-M14-005 | reject and roll back | DB-TC-073 |
| C0682 | hospital_access_grants | granted_by_id | FK | users.id | FR-M14-005 | reject and roll back | DB-TC-073 |
| C0683 | hospital_access_grants | revoked_by_id | FK | users.id | FR-M14-005 | reject and roll back | DB-TC-073 |
| C0684 | hospital_access_grants | hospital_id, membership_id | PARTIAL UNIQUE | revoked_at IS NULL | FR-M14-005 | reject and roll back | DB-TC-073 |
| C0685 | hospital_access_grants | revoked_at, revoked_by_id, created_at | CHECK | revocation values both absent or both present with revoked_at >= created_at | FR-M14-005 | reject and roll back | DB-TC-073 |
