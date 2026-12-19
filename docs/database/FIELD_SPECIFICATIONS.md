# Column dictionary

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

All columns are proposals. Length and precision are in the PostgreSQL type. CharField uses that maximum and DecimalField uses those digits and scale. PointField uses geography and SRID 4326. UTC now and UUID4 are owner-supplied insertion defaults. Explicit means no default. A ForeignKey is stored in the named UUID column. PK denotes the primary key. All uniqueness and checks, including compound and conditional keys, resolve via [constraint IDs](CONSTRAINTS.md). Optional checks apply when supplied. See [indexes](INDEXES.md).

Create and update identify authorized owner services. Never means write once. Owner updates require a permitted transition or correction, access recheck and version increment. Retention codes apply to the whole row including fields and backups under [lifecycle policy](DATA_LIFECYCLE.md). No ordinary deletion. P means eligible public content only after approval, I internal, C confidential, R restricted and S isolated synthetic evidence. Apply the stricter of field and row controls until release.

## Spatial contract

Use WGS 84 longitude X then latitude Y in decimal degrees. Validate raw finite numbers before creating geography because conversion can normalize input. Longitude spans −180 to 180 and latitude −90 to 90 inclusive. Zero accuracy is valid, null means unknown. Manual points require the manual source. Missing evidence stays null, never a default origin. Geography supports metre-based ST_DWithin and GiST candidate filtering. Geometry 4326 is angular and would need conversion or an appropriate projection for metric work. Limit proximity queries to authorized scope and review candidates before linking. No public tracking.

## E01 — outbox_events

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0001 | parse UUID | IX001 | I | M00 | never | M00 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0002 | UTC instant | IX002 | I | M00 | never | M00 |
| event_type | event type for outbox events | varchar(120) | CharField | no | explicit | — | C0003, C0004 | normalize and validate domain vocabulary | — | I | M00 | never | M00 |
| schema_version | schema version for outbox events | integer | IntegerField | no | explicit | — | C0005, C0006 | > 0 | — | I | M00 | never | M00 |
| aggregate_type | aggregate type for outbox events | varchar(120) | CharField | no | explicit | — | C0007, C0008 | normalize and validate domain vocabulary | — | I | M00 | never | M00 |
| aggregate_id | Logical source UUID | uuid | UUIDField | no | explicit | — | C0009 | parse UUID | — | I | M00 | never | M00 |
| scope_org | Logical scope UUID before M01 | uuid | UUIDField | yes | NULL | — | — | parse UUID | — | I | M00 | never | M00 |
| correlation_id | Cross-service request trace | uuid | UUIDField | no | explicit | — | C0010 | parse UUID | — | I | M00 | never | M00 |
| payload | Allowlisted event context only | jsonb | JSONField | no | explicit | — | C0011, C0012 | allowlist keys and redact | — | I | M00 | never | M00 |
| attempts | attempts for outbox events | integer | IntegerField | no | 0 | — | C0013, C0014 | >= 0 | — | I | M00 | M00 | M00 |
| next_at | next at for outbox events | timestamptz | DateTimeField | yes | NULL | — | — | UTC instant | IX002 | I | M00 | M00 | M00 |
| lease_until | lease until for outbox events | timestamptz | DateTimeField | yes | NULL | — | — | UTC instant | IX003 | I | M00 | M00 | M00 |
| completed_at | Terminal processing instant | timestamptz | DateTimeField | yes | NULL | — | C0021 | UTC instant | — | I | M00 | M00 | M00 |
| failure_code | failure code for outbox events | varchar(120) | CharField | yes | NULL | — | C0015 | normalize and validate domain vocabulary | — | I | M00 | M00 | M00 |
| state | Current workflow node | varchar(120) | CharField | no | pending | — | C0016, C0018, C0021 | normalize and validate domain vocabulary | — | I | M00 | M00 | M00 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0019, C0020 | > 0 | — | I | M00 | M00 | M00 |

## E02 — users

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0022 | parse UUID | IX004 | R | M01 | never | M01 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0023 | UTC instant | — | R | M01 | never | M01 |
| login | Normalized synthetic login | varchar(120) | CharField | no | explicit | — | C0024, C0025, C0030 | normalize and validate domain vocabulary | IX005 | R | M01 | never | M01 |
| password | Django encoded password only | varchar(128) | CharField | no | explicit | — | C0026 | Django encoder only | — | R | M01 | M01 | M01 |
| last_login | last login for users | timestamptz | DateTimeField | yes | NULL | — | — | UTC instant | — | R | M01 | M01 | M01 |
| is_active | is active for users | boolean | BooleanField | no | explicit | — | C0027 | strict boolean | — | R | M01 | M01 | M01 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0028, C0029 | > 0 | — | R | M01 | M01 | M01 |

## E03 — organizations

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0031 | parse UUID | IX006 | C | M01 | never | M01 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0032 | UTC instant | — | C | M01 | never | M01 |
| code | code for organizations | varchar(120) | CharField | no | explicit | — | C0033, C0034, C0043 | normalize and validate domain vocabulary | IX007 | C | M01 | never | M01 |
| display_name | display name for organizations | varchar(120) | CharField | no | explicit | — | C0035, C0036 | normalize and validate domain vocabulary | — | C | M01 | M01 | M01 |
| intake | Dedicated anonymous intake marker | boolean | BooleanField | no | explicit | — | C0037 | strict boolean | — | C | M01 | never | M01 |
| state | Current workflow node | varchar(120) | CharField | no | active | — | C0038, C0040 | normalize and validate domain vocabulary | — | C | M01 | M01 | M01 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0041, C0042 | > 0 | — | C | M01 | M01 | M01 |

## E04 — memberships

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0044 | parse UUID | IX008 | C | M01 | never | M01 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0045 | UTC instant | — | C | M01 | never | M01 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0046, C0047, C0057 | resolve scoped parent | IX009 | C | M01 | never | M01 |
| user_id | user reference to users | uuid | ForeignKey | no | explicit | users.id | C0048, C0049, C0057 | resolve scoped parent | IX009, IX010 | R | M01 | never | M01 |
| role | Scoped actor category | varchar(120) | CharField | no | explicit | — | C0050, C0051, C0057 | normalize and validate domain vocabulary | IX009 | C | M01 | M01 | M01 |
| state | Current workflow node | varchar(120) | CharField | no | pending | — | C0052, C0054 | normalize and validate domain vocabulary | — | C | M01 | M01 | M01 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0055, C0056 | > 0 | — | C | M01 | M01 | M01 |

## E05 — audit_events

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0058 | parse UUID | IX011 | C | M02 | never | M02 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0059 | UTC instant | IX012 | C | M02 | never | M02 |
| org_id | Server-assigned tenant | uuid | ForeignKey | yes | NULL | organizations.id | C0060 | resolve scoped parent | IX012 | C | M02 | never | M02 |
| actor_id | actor reference to users | uuid | ForeignKey | yes | NULL | users.id | C0061 | resolve scoped parent | IX013 | R | M02 | never | M02 |
| action | action for audit events | varchar(120) | CharField | no | explicit | — | C0062, C0063 | normalize and validate domain vocabulary | — | C | M02 | never | M02 |
| target_type | target type for audit events | varchar(120) | CharField | no | explicit | — | C0064, C0065 | normalize and validate domain vocabulary | — | C | M02 | never | M02 |
| target_id | Logical resource UUID | uuid | UUIDField | no | explicit | — | C0066 | parse UUID | — | C | M02 | never | M02 |
| correlation_id | Cross-service request trace | uuid | UUIDField | no | explicit | — | C0067 | parse UUID | — | C | M02 | never | M02 |
| outcome | Controlled result code | varchar(120) | CharField | no | explicit | — | C0068, C0069 | normalize and validate domain vocabulary | — | C | M02 | never | M02 |
| metadata | Redacted nonrelational context | jsonb | JSONField | no | explicit | — | C0070, C0071 | allowlist keys and redact | — | C | M02 | never | M02 |

## E06 — security_events

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0072 | parse UUID | IX014 | C | M02 | never | M02 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0073 | UTC instant | — | C | M02 | never | M02 |
| org_id | Server-assigned tenant | uuid | ForeignKey | yes | NULL | organizations.id | C0074 | resolve scoped parent | IX016 | C | M02 | never | M02 |
| actor_id | actor reference to users | uuid | ForeignKey | yes | NULL | users.id | C0075 | resolve scoped parent | IX017 | R | M02 | never | M02 |
| action | action for security events | varchar(120) | CharField | no | explicit | — | C0076, C0077 | normalize and validate domain vocabulary | — | C | M02 | never | M02 |
| target_type | target type for security events | varchar(120) | CharField | yes | NULL | — | C0078 | normalize and validate domain vocabulary | — | C | M02 | never | M02 |
| target_id | Logical resource UUID | uuid | UUIDField | yes | NULL | — | — | parse UUID | — | C | M02 | never | M02 |
| correlation_id | Cross-service request trace | uuid | UUIDField | no | explicit | — | C0079 | parse UUID | IX015 | C | M02 | never | M02 |
| outcome | Controlled result code | varchar(120) | CharField | no | explicit | — | C0080, C0081 | normalize and validate domain vocabulary | — | C | M02 | never | M02 |
| metadata | Redacted nonrelational context | jsonb | JSONField | no | explicit | — | C0082, C0083 | allowlist keys and redact | — | C | M02 | never | M02 |

## E07 — reports

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0084 | parse UUID | IX018 | R | M03 | never | M03 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0085 | UTC instant | IX021 | R | M03 | never | M03 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0086, C0087, C0103 | resolve scoped parent | IX020, IX021 | R | M03 | never | M03 |
| client_uuid | Stable intake key | uuid | UUIDField | no | explicit | — | C0088, C0103 | parse UUID | IX020 | R | M03 | never | M03 |
| fingerprint | Digest of canonical request | varchar(64) | CharField | no | explicit | — | C0089, C0090 | 64 lowercase hex characters | — | R | M03 | never | M03 |
| reporter_id | reporter reference to users | uuid | ForeignKey | yes | NULL | users.id | C0091 | resolve scoped parent | IX022 | R | M03 | never | M03 |
| description | description for reports | text | TextField | no | explicit | — | C0092, C0093 | minimize and validate text | — | R | M03 | never | M03 |
| language | language for reports | varchar(2) | CharField | no | explicit | — | C0094, C0095 | in en, ta | — | R | M03 | never | M03 |
| observed_at | Reported observation instant | timestamptz | DateTimeField | yes | NULL | — | — | UTC instant | — | R | M03 | never | M03 |
| victim_estimate | victim estimate for reports | integer | IntegerField | yes | NULL | — | C0096 | >= 0 | — | R | M03 | never | M03 |
| point | WGS84 evidence position | geography(Point,4326) | PointField | yes | NULL | — | C0097, C0104 | validate raw longitude then latitude before cast | IX019 | R | M03 | never | M03 |
| accuracy_m | Uncertainty radius in metres | numeric(10,2) | DecimalField | yes | NULL | — | C0098, C0104 | >= 0 | — | R | M03 | never | M03 |
| source | Evidence origin | varchar(120) | CharField | no | explicit | — | C0099, C0100, C0105 | normalize and validate domain vocabulary | — | R | M03 | never | M03 |
| location_note | location note for reports | text | TextField | yes | NULL | — | C0101 | minimize and validate text | — | R | M03 | never | M03 |
| hazards | hazards for reports | text | TextField | yes | NULL | — | C0102 | minimize and validate text | — | R | M03 | never | M03 |

## E08 — report_addenda

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0106 | parse UUID | IX023 | R | M03 | never | M03 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0107 | UTC instant | — | R | M03 | never | M03 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0108, C0109 | resolve scoped parent | IX025 | R | M03 | never | M03 |
| report_id | report reference to reports | uuid | ForeignKey | no | explicit | reports.id | C0110, C0111, C0117 | resolve scoped parent | IX024 | R | M03 | never | M03 |
| author_id | author reference to users | uuid | ForeignKey | yes | NULL | users.id | C0112, C0118 | resolve scoped parent | IX026 | R | M03 | never | M03 |
| receipt_id | receipt reference to report_receipts | uuid | ForeignKey | yes | NULL | report_receipts.id | C0113, C0118 | resolve scoped parent | IX027 | R | M03 | never | M03 |
| correction | correction for report addenda | text | TextField | no | explicit | — | C0114, C0115 | minimize and validate text | — | R | M03 | never | M03 |
| operation_id | operation for report addenda | uuid | UUIDField | no | explicit | — | C0116, C0117 | parse UUID | IX024 | R | M03 | never | M03 |

## E09 — attachments

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0119 | parse UUID | IX028 | R | M03 | never | M03 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0120 | UTC instant | — | R | M03 | never | M03 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0121, C0122, C0133 | resolve scoped parent | IX029 | R | M03 | never | M03 |
| report_id | report reference to reports | uuid | ForeignKey | no | explicit | reports.id | C0123, C0124 | resolve scoped parent | IX030 | R | M03 | never | M03 |
| storage_key | Private artifact locator | varchar(120) | CharField | no | explicit | — | C0125, C0126, C0133 | normalize and validate domain vocabulary | IX029 | R | M03 | never | M03 |
| media_type | media type for attachments | varchar(120) | CharField | no | explicit | — | C0127, C0128 | normalize and validate domain vocabulary | — | R | M03 | never | M03 |
| byte_count | byte count for attachments | bigint | BigIntegerField | no | explicit | — | C0129, C0130 | >= 0 | — | R | M03 | never | M03 |
| checksum | checksum for attachments | varchar(64) | CharField | no | explicit | — | C0131, C0132 | 64 lowercase hex characters | — | R | M03 | never | M03 |

## E10 — location_observations

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0134 | parse UUID | IX031 | R | M04 | never | M04 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0135 | UTC instant | — | R | M04 | never | M04 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0136, C0137 | resolve scoped parent | IX033 | R | M04 | never | M04 |
| report_id | report reference to reports | uuid | ForeignKey | no | explicit | reports.id | C0138, C0139 | resolve scoped parent | IX034 | R | M04 | never | M04 |
| point | WGS84 evidence position | geography(Point,4326) | PointField | yes | NULL | — | C0140, C0146 | validate raw longitude then latitude before cast | IX032 | R | M04 | never | M04 |
| accuracy_m | Uncertainty radius in metres | numeric(10,2) | DecimalField | yes | NULL | — | C0141, C0146 | >= 0 | — | R | M04 | never | M04 |
| source | Evidence origin | varchar(120) | CharField | no | explicit | — | C0142, C0143 | normalize and validate domain vocabulary | — | R | M04 | never | M04 |
| observed_at | Reported observation instant | timestamptz | DateTimeField | yes | NULL | — | — | UTC instant | — | R | M04 | never | M04 |
| note | note for location observations | text | TextField | yes | NULL | — | C0144 | minimize and validate text | — | R | M04 | never | M04 |
| recorded_by | recorded by reference to users | uuid | ForeignKey | yes | NULL | users.id | C0145 | resolve scoped parent | IX035 | R | M04 | never | M04 |

## E11 — location_resolutions

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0147 | parse UUID | IX036 | R | M04 | never | M04 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0148 | UTC instant | — | R | M04 | never | M04 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0149, C0150 | resolve scoped parent | IX039 | R | M04 | never | M04 |
| observation_id | observation reference to location_observations | uuid | ForeignKey | no | explicit | location_observations.id | C0151, C0152, C0161 | resolve scoped parent | IX038 | R | M04 | never | M04 |
| point | WGS84 evidence position | geography(Point,4326) | PointField | yes | NULL | — | C0153, C0162 | validate raw longitude then latitude before cast | IX037 | R | M04 | never | M04 |
| accuracy_m | Uncertainty radius in metres | numeric(10,2) | DecimalField | yes | NULL | — | C0154, C0162 | >= 0 | — | R | M04 | never | M04 |
| revision | Sequential content generation | integer | IntegerField | no | explicit | — | C0155, C0156, C0161 | > 0 | IX038 | R | M04 | never | M04 |
| reviewer_id | reviewer reference to users | uuid | ForeignKey | no | explicit | users.id | C0157, C0158 | resolve scoped parent | IX040 | R | M04 | never | M04 |
| rationale | rationale for location resolutions | text | TextField | no | explicit | — | C0159, C0160 | minimize and validate text | — | R | M04 | never | M04 |

## E12 — idempotency_records

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0163 | parse UUID | IX041 | C | M05 | never | M05 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0164, C0176 | UTC instant | — | C | M05 | never | M05 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0165, C0166, C0182 | resolve scoped parent | IX042 | C | M05 | never | M05 |
| operation | operation for idempotency records | varchar(120) | CharField | no | explicit | — | C0167, C0168, C0182 | normalize and validate domain vocabulary | IX042 | C | M05 | never | M05 |
| principal_digest | Pseudonymous replay scope | varchar(64) | CharField | no | explicit | — | C0169, C0170, C0182 | 64 lowercase hex characters | IX042 | R | M05 | never | M05 |
| client_uuid | Stable intake key | uuid | UUIDField | no | explicit | — | C0171, C0182 | parse UUID | IX042 | C | M05 | never | M05 |
| fingerprint | Digest of canonical request | varchar(64) | CharField | no | explicit | — | C0172, C0173 | 64 lowercase hex characters | — | R | M05 | never | M05 |
| result_id | result reference to reports | uuid | ForeignKey | yes | NULL | reports.id | C0174, C0183 | resolve scoped parent | IX044 | C | M05 | M05 | M05 |
| expires_at | expires at for idempotency records | timestamptz | DateTimeField | no | explicit | — | C0175, C0176 | UTC instant | IX043 | C | M05 | never | M05 |
| state | Current workflow node | varchar(120) | CharField | no | processing | — | C0177, C0179, C0183 | normalize and validate domain vocabulary | — | C | M05 | M05 | M05 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0180, C0181 | > 0 | — | C | M05 | M05 | M05 |

## E13 — ai_jobs

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0184 | parse UUID | IX045 | R | M06 | never | M06 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0185 | UTC instant | — | R | M06 | never | M06 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0186, C0187 | resolve scoped parent | IX046 | R | M06 | never | M06 |
| report_id | report reference to reports | uuid | ForeignKey | no | explicit | reports.id | C0188, C0189 | resolve scoped parent | IX047 | R | M06 | never | M06 |
| attachment_id | attachment reference to attachments | uuid | ForeignKey | yes | NULL | attachments.id | C0190 | resolve scoped parent | IX048 | R | M06 | never | M06 |
| task | task for ai jobs | varchar(120) | CharField | no | explicit | — | C0191, C0192 | normalize and validate domain vocabulary | — | R | M06 | never | M06 |
| provider | provider for ai jobs | varchar(120) | CharField | no | explicit | — | C0193, C0194 | normalize and validate domain vocabulary | — | R | M06 | never | M06 |
| provider_version | provider version for ai jobs | varchar(120) | CharField | yes | NULL | — | C0195 | normalize and validate domain vocabulary | — | R | M06 | never | M06 |
| model_version | model version for ai jobs | varchar(120) | CharField | yes | NULL | — | C0196 | normalize and validate domain vocabulary | — | R | M06 | never | M06 |
| failure_code | failure code for ai jobs | varchar(120) | CharField | yes | NULL | — | C0197 | normalize and validate domain vocabulary | — | R | M06 | M06 | M06 |
| state | Current workflow node | varchar(120) | CharField | no | queued | — | C0198, C0200 | normalize and validate domain vocabulary | — | R | M06 | M06 | M06 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0201, C0202 | > 0 | — | R | M06 | M06 | M06 |

## E14 — ai_suggestions

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0203 | parse UUID | IX049 | R | M06 | never | M06 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0204 | UTC instant | — | R | M06 | never | M06 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0205, C0206 | resolve scoped parent | IX050 | R | M06 | never | M06 |
| job_id | job reference to ai_jobs | uuid | ForeignKey | no | explicit | ai_jobs.id | C0207, C0208 | resolve scoped parent | IX051 | R | M06 | never | M06 |
| source_locator | Source excerpt reference without copied text | varchar(120) | CharField | no | explicit | — | C0209, C0210 | normalize and validate domain vocabulary | — | R | M06 | never | M06 |
| suggestion | suggestion for ai suggestions | text | TextField | no | explicit | — | C0211, C0212 | minimize and validate text | — | R | M06 | never | M06 |
| reviewer_id | reviewer reference to users | uuid | ForeignKey | yes | NULL | users.id | C0213, C0219 | resolve scoped parent | IX052 | R | M06 | M06 | M06 |
| reviewed_at | reviewed at for ai suggestions | timestamptz | DateTimeField | yes | NULL | — | C0219 | UTC instant | — | R | M06 | M06 | M06 |
| state | Current workflow node | varchar(120) | CharField | no | pending | — | C0214, C0216, C0219 | normalize and validate domain vocabulary | — | R | M06 | M06 | M06 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0217, C0218 | > 0 | — | R | M06 | M06 | M06 |

## E15 — incidents

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0220 | parse UUID | IX053 | C | M07 | never | M07 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0221 | UTC instant | IX054 | C | M07 | never | M07 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0222, C0223 | resolve scoped parent | IX054 | C | M07 | never | M07 |
| opened_by | opened by reference to users | uuid | ForeignKey | no | explicit | users.id | C0224, C0225 | resolve scoped parent | IX055 | C | M07 | never | M07 |
| resolution_id | Chosen reviewed location | uuid | ForeignKey | yes | NULL | location_resolutions.id | C0226 | resolve scoped parent | IX056 | C | M07 | M07 | M07 |
| state | Current workflow node | varchar(120) | CharField | no | new | — | C0227, C0229 | normalize and validate domain vocabulary | IX054 | C | M07 | M07 | M07 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0230, C0231 | > 0 | — | C | M07 | M07 | M07 |

## E16 — incident_reports

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0232 | parse UUID | IX057 | C | M07 | never | M07 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0233 | UTC instant | — | C | M07 | never | M07 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0234, C0235 | resolve scoped parent | IX059 | C | M07 | never | M07 |
| incident_id | incident reference to incidents | uuid | ForeignKey | no | explicit | incidents.id | C0236, C0237 | resolve scoped parent | IX060 | C | M07 | never | M07 |
| report_id | report reference to reports | uuid | ForeignKey | no | explicit | reports.id | C0238, C0239, C0248 | resolve scoped parent | IX058, IX061 | C | M07 | never | M07 |
| linked_by | linked by reference to users | uuid | ForeignKey | no | explicit | users.id | C0240, C0241 | resolve scoped parent | IX062 | C | M07 | never | M07 |
| reason | reason for incident reports | text | TextField | no | explicit | — | C0242, C0243 | minimize and validate text | — | C | M07 | never | M07 |
| unlinked_at | unlinked at for incident reports | timestamptz | DateTimeField | yes | NULL | — | C0249 | UTC instant | — | C | M07 | M07 | M07 |
| unlinked_by | unlinked by reference to users | uuid | ForeignKey | yes | NULL | users.id | C0244, C0249 | resolve scoped parent | IX063 | C | M07 | M07 | M07 |
| unlink_reason | unlink reason for incident reports | text | TextField | yes | NULL | — | C0245, C0249 | minimize and validate text | — | C | M07 | M07 | M07 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0246, C0247 | > 0 | — | C | M07 | M07 | M07 |

## E17 — match_candidates

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0250 | parse UUID | IX064 | C | M07 | never | M07 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0251 | UTC instant | — | C | M07 | never | M07 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0252, C0253 | resolve scoped parent | IX066 | C | M07 | never | M07 |
| report_id | report reference to reports | uuid | ForeignKey | no | explicit | reports.id | C0254, C0255, C0268 | resolve scoped parent | IX065, IX067 | C | M07 | never | M07 |
| incident_id | incident reference to incidents | uuid | ForeignKey | no | explicit | incidents.id | C0256, C0257, C0268 | resolve scoped parent | IX065, IX068 | C | M07 | never | M07 |
| basis | basis for match candidates | text | TextField | no | explicit | — | C0258, C0259 | minimize and validate text | — | C | M07 | never | M07 |
| method_version | method version for match candidates | varchar(120) | CharField | no | explicit | — | C0260, C0261 | normalize and validate domain vocabulary | — | C | M07 | never | M07 |
| reviewer_id | reviewer reference to users | uuid | ForeignKey | yes | NULL | users.id | C0262 | resolve scoped parent | IX069 | C | M07 | M07 | M07 |
| reviewed_at | reviewed at for match candidates | timestamptz | DateTimeField | yes | NULL | — | — | UTC instant | — | C | M07 | M07 | M07 |
| state | Current workflow node | varchar(120) | CharField | no | pending | — | C0263, C0265 | normalize and validate domain vocabulary | — | C | M07 | M07 | M07 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0266, C0267 | > 0 | — | C | M07 | M07 | M07 |

## E18 — incident_events

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0269 | parse UUID | IX070 | C | M07 | never | M07 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0270 | UTC instant | — | C | M07 | never | M07 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0271, C0272 | resolve scoped parent | IX072 | C | M07 | never | M07 |
| incident_id | incident reference to incidents | uuid | ForeignKey | no | explicit | incidents.id | C0273, C0274, C0286 | resolve scoped parent | IX071 | C | M07 | never | M07 |
| sequence | Parent-local history position | integer | IntegerField | no | explicit | — | C0275, C0276, C0286 | > 0 | IX071 | C | M07 | never | M07 |
| event_type | event type for incident events | varchar(120) | CharField | no | explicit | — | C0277, C0278 | normalize and validate domain vocabulary | — | C | M07 | never | M07 |
| actor_id | actor reference to users | uuid | ForeignKey | no | explicit | users.id | C0279, C0280 | resolve scoped parent | IX073 | R | M07 | never | M07 |
| link_id | link reference to incident_reports | uuid | ForeignKey | yes | NULL | incident_reports.id | C0281 | resolve scoped parent | IX074 | C | M07 | never | M07 |
| prior_state | prior state for incident events | varchar(120) | CharField | yes | NULL | — | C0282 | normalize and validate domain vocabulary | — | C | M07 | never | M07 |
| next_state | next state for incident events | varchar(120) | CharField | yes | NULL | — | C0283 | normalize and validate domain vocabulary | — | C | M07 | never | M07 |
| rationale | rationale for incident events | text | TextField | no | explicit | — | C0284, C0285 | minimize and validate text | — | C | M07 | never | M07 |

## E19 — hazard_observations

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0287 | parse UUID | IX075 | R | M08 | never | M08 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0288 | UTC instant | — | R | M08 | never | M08 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0289, C0290 | resolve scoped parent | IX076 | R | M08 | never | M08 |
| incident_id | incident reference to incidents | uuid | ForeignKey | no | explicit | incidents.id | C0291, C0292 | resolve scoped parent | IX077 | R | M08 | never | M08 |
| report_id | report reference to reports | uuid | ForeignKey | yes | NULL | reports.id | C0293 | resolve scoped parent | IX078 | R | M08 | never | M08 |
| observed_at | Reported observation instant | timestamptz | DateTimeField | no | explicit | — | C0294 | UTC instant | — | R | M08 | never | M08 |
| source | Evidence origin | varchar(120) | CharField | no | explicit | — | C0295, C0296 | normalize and validate domain vocabulary | — | R | M08 | never | M08 |
| statement | statement for hazard observations | text | TextField | no | explicit | — | C0297, C0298 | minimize and validate text | — | R | M08 | never | M08 |
| supersedes_id | supersedes reference to hazard_observations | uuid | ForeignKey | yes | NULL | hazard_observations.id | C0299 | resolve scoped parent | IX079 | R | M08 | never | M08 |
| reviewer_id | reviewer reference to users | uuid | ForeignKey | yes | NULL | users.id | C0300 | resolve scoped parent | IX080 | R | M08 | M08 | M08 |
| reviewed_at | reviewed at for hazard observations | timestamptz | DateTimeField | yes | NULL | — | — | UTC instant | — | R | M08 | M08 | M08 |
| state | Current workflow node | varchar(120) | CharField | no | reported | — | C0301, C0303 | normalize and validate domain vocabulary | — | R | M08 | M08 | M08 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0304, C0305 | > 0 | — | R | M08 | M08 | M08 |

## E20 — victims

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0306 | parse UUID | IX081 | R | M09 | never | M09 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0307 | UTC instant | — | R | M09 | never | M09 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0308, C0309 | resolve scoped parent | IX083 | R | M09 | never | M09 |
| incident_id | incident reference to incidents | uuid | ForeignKey | no | explicit | incidents.id | C0310, C0311, C0314 | resolve scoped parent | IX082 | R | M09 | never | M09 |
| alias | Synthetic incident-local label | varchar(120) | CharField | no | explicit | — | C0312, C0313, C0314 | normalize and validate domain vocabulary | IX082 | R | M09 | never | M09 |

## E21 — victim_observations

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0315 | parse UUID | IX084 | R | M09 | never | M09 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0316 | UTC instant | — | R | M09 | never | M09 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0317, C0318 | resolve scoped parent | IX085 | R | M09 | never | M09 |
| victim_id | victim reference to victims | uuid | ForeignKey | no | explicit | victims.id | C0319, C0320 | resolve scoped parent | IX086 | R | M09 | never | M09 |
| observer_id | observer reference to users | uuid | ForeignKey | no | explicit | users.id | C0321, C0322 | resolve scoped parent | IX087 | R | M09 | never | M09 |
| observed_at | Reported observation instant | timestamptz | DateTimeField | no | explicit | — | C0323 | UTC instant | — | R | M09 | never | M09 |
| observation | observation for victim observations | text | TextField | no | explicit | — | C0324, C0325 | minimize and validate text | — | R | M09 | never | M09 |

## E22 — guidance_articles

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0326 | parse UUID | IX088 | I | M10 | never | M10 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0327 | UTC instant | — | I | M10 | never | M10 |
| org_id | Owning organization | uuid | ForeignKey | no | explicit | organizations.id | C0330 | require active administrator membership | IX089 | I | M10 | never | M10 |
| topic | Guidance article label | varchar(120) | CharField | no | explicit | — | C0328, C0329, C0330 | normalize and validate domain vocabulary | IX089 | I | M10 | never | M10 |

## E23 — guidance_versions

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0331 | parse UUID | IX090 | I | M10 | never | M10 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0332 | UTC instant | — | I | M10 | never | M10 |
| article_id | article reference to guidance_articles | uuid | ForeignKey | no | explicit | guidance_articles.id | C0333, C0334, C0348, C0349 | resolve scoped parent | IX091, IX092 | I | M10 | never | M10 |
| language | language for guidance versions | varchar(2) | CharField | no | explicit | — | C0335, C0336, C0348, C0349 | in en, ta | IX091, IX092 | I | M10 | never | M10 |
| revision | Sequential content generation | integer | IntegerField | no | explicit | — | C0337, C0338, C0348 | > 0 | IX091 | I | M10 | never | M10 |
| content | content for guidance versions | text | TextField | no | explicit | — | C0339, C0340 | minimize and validate text | — | P | M10 | never | M10 |
| approved_by | approved by reference to users | uuid | ForeignKey | yes | NULL | users.id | C0341, C0350 | resolve scoped parent | IX093 | I | M10 | M10 | M10 |
| approved_at | approved at for guidance versions | timestamptz | DateTimeField | yes | NULL | — | C0350 | UTC instant | — | I | M10 | M10 | M10 |
| cache_allowed | Article cache eligibility | boolean | BooleanField | no | false | — | C0342 | false in the approved `m10` profile | — | I | M10 | never | M10 |
| state | Current workflow node | varchar(120) | CharField | no | draft | — | C0343, C0345, C0350 | normalize and validate domain vocabulary | — | I | M10 | M10 | M10 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0346, C0347 | > 0 | — | I | M10 | M10 | M10 |

## E24 — volunteer_profiles

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0351 | parse UUID | IX094 | R | M11 | never | M11 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0352 | UTC instant | — | R | M11 | never | M11 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0353, C0354, C0365 | resolve scoped parent | IX095 | R | M11 | never | M11 |
| user_id | user reference to users | uuid | ForeignKey | no | explicit | users.id | C0355, C0356, C0365 | resolve scoped parent | IX095, IX096 | R | M11 | never | M11 |
| adult_verified | adult verified for volunteer profiles | boolean | BooleanField | no | explicit | — | C0357, C0366 | strict boolean | — | R | M11 | M11 | M11 |
| available | available for volunteer profiles | boolean | BooleanField | no | explicit | — | C0358 | strict boolean | — | R | M11 | M11 | M11 |
| reviewer_id | reviewer reference to users | uuid | ForeignKey | yes | NULL | users.id | C0359 | resolve scoped parent | IX097 | R | M11 | M11 | M11 |
| valid_until | Eligibility cutoff | timestamptz | DateTimeField | yes | NULL | — | C0366 | UTC instant | — | R | M11 | M11 | M11 |
| state | Current workflow node | varchar(120) | CharField | no | pending | — | C0360, C0362, C0366 | normalize and validate domain vocabulary | — | R | M11 | M11 | M11 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0363, C0364 | > 0 | — | R | M11 | M11 | M11 |

## E25 — qualifications

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0367 | parse UUID | IX098 | R | M11 | never | M11 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0368 | UTC instant | — | R | M11 | never | M11 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0369, C0370 | resolve scoped parent | IX099 | R | M11 | never | M11 |
| profile_id | profile reference to volunteer_profiles | uuid | ForeignKey | no | explicit | volunteer_profiles.id | C0371, C0372 | resolve scoped parent | IX100 | R | M11 | never | M11 |
| category | category for qualifications | varchar(120) | CharField | no | explicit | — | C0373, C0374 | normalize and validate domain vocabulary | — | R | M11 | never | M11 |
| verified_by | verified by reference to users | uuid | ForeignKey | no | explicit | users.id | C0375, C0376 | resolve scoped parent | IX101 | R | M11 | never | M11 |
| verified_at | verified at for qualifications | timestamptz | DateTimeField | no | explicit | — | C0377, C0379 | UTC instant | — | R | M11 | never | M11 |
| valid_until | Eligibility cutoff | timestamptz | DateTimeField | no | explicit | — | C0378, C0379 | UTC instant | — | R | M11 | never | M11 |

## E26 — volunteer_tasks

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0380 | parse UUID | IX102 | C | M11 | never | M11 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0381 | UTC instant | — | C | M11 | never | M11 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0382, C0383 | resolve scoped parent | IX103 | C | M11 | never | M11 |
| profile_id | profile reference to volunteer_profiles | uuid | ForeignKey | no | explicit | volunteer_profiles.id | C0384, C0385 | resolve scoped parent | IX104 | C | M11 | never | M11 |
| incident_id | incident reference to incidents | uuid | ForeignKey | no | explicit | incidents.id | C0386, C0387 | resolve scoped parent | IX105 | C | M11 | never | M11 |
| decision_id | decision reference to dispatch_decisions | uuid | ForeignKey | no | explicit | dispatch_decisions.id | C0388, C0389 | resolve scoped parent | IX106 | C | M11 | never | M11 |
| message_id | message reference to messages | uuid | ForeignKey | yes | NULL | messages.id | C0390 | resolve scoped parent | IX107 | C | M11 | M11 | M11 |
| assigned_by | assigned by reference to users | uuid | ForeignKey | no | explicit | users.id | C0391, C0392 | resolve scoped parent | IX108 | C | M11 | never | M11 |
| state | Current workflow node | varchar(120) | CharField | no | assigned | — | C0393, C0395 | normalize and validate domain vocabulary | — | C | M11 | M11 | M11 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0396, C0397 | > 0 | — | C | M11 | M11 | M11 |

## E27 — dispatch_decisions

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0398 | parse UUID | IX109 | C | M12 | never | M12 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0399 | UTC instant | — | C | M12 | never | M12 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0400, C0401, C0411 | resolve scoped parent | IX110 | C | M12 | never | M12 |
| incident_id | incident reference to incidents | uuid | ForeignKey | no | explicit | incidents.id | C0402, C0403 | resolve scoped parent | IX111 | C | M12 | never | M12 |
| actor_id | actor reference to users | uuid | ForeignKey | no | explicit | users.id | C0404, C0405 | resolve scoped parent | IX112 | R | M12 | never | M12 |
| decision | decision for dispatch decisions | varchar(120) | CharField | no | explicit | — | C0406, C0407 | normalize and validate domain vocabulary | — | C | M12 | never | M12 |
| rationale | rationale for dispatch decisions | text | TextField | no | explicit | — | C0408, C0409 | minimize and validate text | — | C | M12 | never | M12 |
| operation_id | operation for dispatch decisions | uuid | UUIDField | no | explicit | — | C0410, C0411 | parse UUID | IX110 | C | M12 | never | M12 |

## E28 — resources

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0412 | parse UUID | IX113 | I | M13 | never | M13 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0413 | UTC instant | — | I | M13 | never | M13 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0414, C0415, C0425 | resolve scoped parent | IX114, IX115 | I | M13 | never | M13 |
| code | code for resources | varchar(120) | CharField | no | explicit | — | C0416, C0417, C0425 | normalize and validate domain vocabulary | IX114 | I | M13 | never | M13 |
| category | category for resources | varchar(120) | CharField | no | explicit | — | C0418, C0419 | normalize and validate domain vocabulary | IX115 | I | M13 | never | M13 |
| state | Current workflow node | varchar(120) | CharField | no | available | — | C0420, C0422 | normalize and validate domain vocabulary | IX115 | I | M13 | M13 | M13 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0423, C0424 | > 0 | — | I | M13 | M13 | M13 |

## E29 — resource_status_events

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0426 | parse UUID | IX116 | C | M13 | never | M13 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0427 | UTC instant | — | C | M13 | never | M13 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0428, C0429 | resolve scoped parent | IX118 | C | M13 | never | M13 |
| resource_id | resource reference to resources | uuid | ForeignKey | no | explicit | resources.id | C0430, C0431, C0442 | resolve scoped parent | IX117 | C | M13 | never | M13 |
| assignment_id | assignment reference to assignments | uuid | ForeignKey | yes | NULL | assignments.id | C0432 | resolve scoped parent | IX119 | C | M13 | never | M13 |
| actor_id | actor reference to users | uuid | ForeignKey | no | explicit | users.id | C0433, C0434 | resolve scoped parent | IX120 | R | M13 | never | M13 |
| sequence | Parent-local history position | integer | IntegerField | no | explicit | — | C0435, C0436, C0442 | > 0 | IX117 | C | M13 | never | M13 |
| prior_state | prior state for resource status events | varchar(120) | CharField | yes | NULL | — | C0437 | normalize and validate domain vocabulary | — | C | M13 | never | M13 |
| next_state | next state for resource status events | varchar(120) | CharField | no | explicit | — | C0438, C0439 | normalize and validate domain vocabulary | — | C | M13 | never | M13 |
| reason | reason for resource status events | text | TextField | no | explicit | — | C0440, C0441 | minimize and validate text | — | C | M13 | never | M13 |

## E30 — assignments

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0443 | parse UUID | IX121 | C | M13 | never | M13 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0444 | UTC instant | — | C | M13 | never | M13 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0445, C0446 | resolve scoped parent | IX123 | C | M13 | never | M13 |
| resource_id | resource reference to resources | uuid | ForeignKey | no | explicit | resources.id | C0447, C0448, C0459 | resolve scoped parent | IX122, IX124 | C | M13 | never | M13 |
| decision_id | decision reference to dispatch_decisions | uuid | ForeignKey | no | explicit | dispatch_decisions.id | C0449, C0450 | resolve scoped parent | IX125 | C | M13 | never | M13 |
| assigned_by | assigned by reference to users | uuid | ForeignKey | no | explicit | users.id | C0451, C0452 | resolve scoped parent | IX126 | C | M13 | never | M13 |
| accepted_by | accepted by reference to users | uuid | ForeignKey | yes | NULL | users.id | C0453, C0460 | resolve scoped parent | IX127 | C | M13 | M13 | M13 |
| accepted_at | accepted at for assignments | timestamptz | DateTimeField | yes | NULL | — | C0460 | UTC instant | — | C | M13 | M13 | M13 |
| state | Current workflow node | varchar(120) | CharField | no | proposed | — | C0454, C0456, C0460 | normalize and validate domain vocabulary | — | C | M13 | M13 | M13 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0457, C0458 | > 0 | — | C | M13 | M13 | M13 |

M13 approval adds required `assignments.responder_id`, a protected foreign key
to `memberships.id`. The service verifies active responder role and common
organization on assignment creation and rechecks exact membership for responder
actions. See [M13 contract changes](../deployment/M13_ACCEPTANCE.md#approved-contract-changes).

## E31 — hospitals

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0461 | parse UUID | IX128 | I | M14 | never | M14 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0462 | UTC instant | — | I | M14 | never | M14 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0463, C0464, C0471 | resolve scoped parent | IX129 | I | M14 | never | M14 |
| code | code for hospitals | varchar(120) | CharField | no | explicit | — | C0465, C0466, C0471 | normalize and validate domain vocabulary | IX129 | I | M14 | never | M14 |
| label | label for hospitals | varchar(120) | CharField | no | explicit | — | C0467, C0468 | normalize and validate domain vocabulary | — | I | M14 | M14 | M14 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0469, C0470 | > 0 | — | I | M14 | M14 | M14 |

## E32 — hospital_capabilities

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0472 | parse UUID | IX130 | I | M14 | never | M14 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0473 | UTC instant | — | I | M14 | never | M14 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0474, C0475 | resolve scoped parent | IX132 | I | M14 | never | M14 |
| hospital_id | hospital reference to hospitals | uuid | ForeignKey | no | explicit | hospitals.id | C0476, C0477, C0480 | resolve scoped parent | IX131 | I | M14 | never | M14 |
| capability | capability for hospital capabilities | varchar(120) | CharField | no | explicit | — | C0478, C0479, C0480 | normalize and validate domain vocabulary | IX131 | I | M14 | never | M14 |

## E33 — readiness_snapshots

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0481 | parse UUID | IX133 | C | M14 | never | M14 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0482 | UTC instant | IX134 | C | M14 | never | M14 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0483, C0484 | resolve scoped parent | IX135 | C | M14 | never | M14 |
| hospital_id | hospital reference to hospitals | uuid | ForeignKey | no | explicit | hospitals.id | C0485, C0486 | resolve scoped parent | IX134 | C | M14 | never | M14 |
| observed_at | Reported observation instant | timestamptz | DateTimeField | no | explicit | — | C0487 | UTC instant | IX134 | C | M14 | never | M14 |
| available_count | available count for readiness snapshots | integer | IntegerField | yes | NULL | — | C0488 | >= 0 | — | C | M14 | never | M14 |
| recorded_by | recorded by reference to users | uuid | ForeignKey | no | explicit | users.id | C0489, C0490 | resolve scoped parent | IX136 | C | M14 | never | M14 |

## E34 — handovers

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0491 | parse UUID | IX137 | R | M15 | never | M15 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0492 | UTC instant | — | R | M15 | never | M15 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0493, C0494 | resolve scoped parent | IX138 | R | M15 | never | M15 |
| victim_id | victim reference to victims | uuid | ForeignKey | no | explicit | victims.id | C0495, C0496 | resolve scoped parent | IX139 | R | M15 | never | M15 |
| assignment_id | assignment reference to assignments | uuid | ForeignKey | no | explicit | assignments.id | C0497, C0498 | resolve scoped parent | IX140 | R | M15 | never | M15 |
| hospital_id | hospital reference to hospitals | uuid | ForeignKey | no | explicit | hospitals.id | C0499, C0500 | resolve scoped parent | IX141 | R | M15 | never | M15 |
| created_by | created by reference to users | uuid | ForeignKey | no | explicit | users.id | C0501, C0502 | resolve scoped parent | IX142 | R | M15 | never | M15 |
| state | Current workflow node | varchar(120) | CharField | no | draft | — | C0503, C0505 | normalize and validate domain vocabulary | — | R | M15 | M15 | M15 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0506, C0507 | > 0 | — | R | M15 | M15 | M15 |

## E35 — handover_versions

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0508 | parse UUID | IX143 | R | M15 | never | M15 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0509 | UTC instant | — | R | M15 | never | M15 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0510, C0511 | resolve scoped parent | IX146 | R | M15 | never | M15 |
| handover_id | handover reference to handovers | uuid | ForeignKey | no | explicit | handovers.id | C0512, C0513, C0524 | resolve scoped parent | IX144 | R | M15 | never | M15 |
| revision | Sequential content generation | integer | IntegerField | no | explicit | — | C0514, C0515, C0524 | > 0 | IX144 | R | M15 | never | M15 |
| author_id | author reference to users | uuid | ForeignKey | no | explicit | users.id | C0516, C0517 | resolve scoped parent | IX147 | R | M15 | never | M15 |
| observation_id | observation reference to victim_observations | uuid | ForeignKey | yes | NULL | victim_observations.id | C0518 | resolve scoped parent | IX148 | R | M15 | never | M15 |
| summary | summary for handover versions | text | TextField | no | explicit | — | C0519, C0520 | minimize and validate text | — | R | M15 | never | M15 |
| message_id | message reference to messages | uuid | ForeignKey | yes | NULL | messages.id | C0521, C0525 | resolve scoped parent | IX145 | R | M15 | M15 | M15 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0522, C0523 | > 0 | — | R | M15 | M15 | M15 |

## E36 — handover_acknowledgements

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0526 | parse UUID | IX149 | R | M15 | never | M15 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0527 | UTC instant | — | R | M15 | never | M15 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0528, C0529 | resolve scoped parent | IX151 | R | M15 | never | M15 |
| version_id | version reference to handover_versions | uuid | ForeignKey | no | explicit | handover_versions.id | C0530, C0531, C0534 | resolve scoped parent | IX150 | R | M15 | never | M15 |
| acknowledged_by | acknowledged by reference to users | uuid | ForeignKey | no | explicit | users.id | C0532, C0533 | resolve scoped parent | IX152 | R | M15 | never | M15 |

## E37 — messages

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0535 | parse UUID | IX153 | C | M16 | never | M16 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0536 | UTC instant | IX155 | C | M16 | never | M16 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0537, C0538 | resolve scoped parent | IX155 | C | M16 | never | M16 |
| incident_id | incident reference to incidents | uuid | ForeignKey | no | explicit | incidents.id | C0539, C0540 | resolve scoped parent | IX156 | C | M16 | never | M16 |
| recipient_id | recipient reference to memberships | uuid | ForeignKey | no | explicit | memberships.id | C0541, C0542, C0552 | resolve scoped parent | IX154, IX157 | C | M16 | never | M16 |
| source_event_id | source event reference to outbox_events | uuid | ForeignKey | no | explicit | outbox_events.id | C0543, C0544, C0552 | resolve scoped parent | IX154 | C | M16 | never | M16 |
| template | template for messages | varchar(120) | CharField | no | explicit | — | C0545, C0546 | normalize and validate domain vocabulary | — | C | M16 | never | M16 |
| state | Current workflow node | varchar(120) | CharField | no | queued | — | C0547, C0549 | normalize and validate domain vocabulary | IX155 | C | M16 | M16 | M16 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0550, C0551 | > 0 | — | C | M16 | M16 | M16 |

## E38 — delivery_attempts

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0553 | parse UUID | IX158 | C | M16 | never | M16 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0554 | UTC instant | — | C | M16 | never | M16 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0555, C0556 | resolve scoped parent | IX160 | C | M16 | never | M16 |
| message_id | message reference to messages | uuid | ForeignKey | no | explicit | messages.id | C0557, C0558, C0564 | resolve scoped parent | IX159 | C | M16 | never | M16 |
| attempt | attempt for delivery attempts | integer | IntegerField | no | explicit | — | C0559, C0560, C0564 | > 0 | IX159 | C | M16 | never | M16 |
| outcome | Controlled result code | varchar(120) | CharField | no | explicit | — | C0561, C0562 | normalize and validate domain vocabulary | — | C | M16 | never | M16 |
| error_code | error code for delivery attempts | varchar(120) | CharField | yes | NULL | — | C0563 | normalize and validate domain vocabulary | — | C | M16 | never | M16 |
| next_retry_at | next retry at for delivery attempts | timestamptz | DateTimeField | yes | NULL | — | — | UTC instant | — | C | M16 | never | M16 |

## E39 — message_acknowledgements

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0565 | parse UUID | IX161 | C | M16 | never | M16 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0566 | UTC instant | — | C | M16 | never | M16 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0567, C0568 | resolve scoped parent | IX163 | C | M16 | never | M16 |
| message_id | message reference to messages | uuid | ForeignKey | no | explicit | messages.id | C0569, C0570, C0573 | resolve scoped parent | IX162 | C | M16 | never | M16 |
| actor_id | actor reference to users | uuid | ForeignKey | no | explicit | users.id | C0571, C0572 | resolve scoped parent | IX164 | R | M16 | never | M16 |

## E40 — integration_configs

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0574 | parse UUID | IX165 | I | M17 | never | M17 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0575 | UTC instant | — | I | M17 | never | M17 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0576, C0577, C0585 | resolve scoped parent | IX166 | I | M17 | never | M17 |
| adapter | adapter for integration configs | varchar(120) | CharField | no | explicit | — | C0578, C0579, C0585 | normalize and validate domain vocabulary | IX166 | I | M17 | never | M17 |
| mode | mode for integration configs | varchar(120) | CharField | no | explicit | — | C0580, C0581, C0586 | normalize and validate domain vocabulary | — | I | M17 | never | M17 |
| enabled | enabled for integration configs | boolean | BooleanField | no | explicit | — | C0582 | strict boolean | — | I | M17 | M17 | M17 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0583, C0584 | > 0 | — | I | M17 | M17 | M17 |

## E41 — external_references

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0587 | parse UUID | IX167 | C | M17 | never | M17 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0588 | UTC instant | — | C | M17 | never | M17 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0589, C0590 | resolve scoped parent | IX169 | C | M17 | never | M17 |
| config_id | config reference to integration_configs | uuid | ForeignKey | no | explicit | integration_configs.id | C0591, C0592, C0597 | resolve scoped parent | IX168 | C | M17 | never | M17 |
| mock_key | mock key for external references | varchar(120) | CharField | no | explicit | — | C0593, C0594, C0597 | normalize and validate domain vocabulary | IX168 | C | M17 | never | M17 |
| resource_id | resource reference to resources | uuid | ForeignKey | yes | NULL | resources.id | C0595, C0598 | resolve scoped parent | IX170 | C | M17 | never | M17 |
| hospital_id | hospital reference to hospitals | uuid | ForeignKey | yes | NULL | hospitals.id | C0596, C0598 | resolve scoped parent | IX171 | C | M17 | never | M17 |

## E42 — integration_attempts

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0599 | parse UUID | IX172 | I | M17 | never | M17 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0600 | UTC instant | — | I | M17 | never | M17 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0601, C0602 | resolve scoped parent | IX173 | I | M17 | never | M17 |
| config_id | config reference to integration_configs | uuid | ForeignKey | no | explicit | integration_configs.id | C0603, C0604 | resolve scoped parent | IX174 | I | M17 | never | M17 |
| reference_id | reference reference to external_references | uuid | ForeignKey | yes | NULL | external_references.id | C0605 | resolve scoped parent | IX175 | I | M17 | never | M17 |
| correlation_id | Cross-service request trace | uuid | UUIDField | no | explicit | — | C0606 | parse UUID | — | I | M17 | never | M17 |
| outcome | Controlled result code | varchar(120) | CharField | no | explicit | — | C0607, C0608 | normalize and validate domain vocabulary | — | I | M17 | never | M17 |
| failure_code | failure code for integration attempts | varchar(120) | CharField | yes | NULL | — | C0609 | normalize and validate domain vocabulary | — | I | M17 | never | M17 |

## E43 — simulation_runs

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0610 | parse UUID | IX176 | S | M19 | never | M19 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0611 | UTC instant | — | S | M19 | never | M19 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0612, C0613 | resolve scoped parent | IX177 | S | M19 | never | M19 |
| scenario_id | scenario reference to scenario_definitions | uuid | ForeignKey | no | explicit | scenario_definitions.id | C0614, C0615 | resolve scoped parent | IX178 | S | M19 | never | M19 |
| operator_id | operator reference to users | uuid | ForeignKey | no | explicit | users.id | C0616, C0617 | resolve scoped parent | IX179 | S | M19 | never | M19 |
| seed | Synthetic replay seed | bigint | BigIntegerField | no | explicit | — | C0618, C0619 | >= 0 | — | S | M19 | never | M19 |
| environment | environment for simulation runs | varchar(120) | CharField | no | explicit | — | C0620, C0621, C0627 | normalize and validate domain vocabulary | — | S | M19 | never | M19 |
| completed_at | Terminal processing instant | timestamptz | DateTimeField | yes | NULL | — | — | UTC instant | — | S | M19 | M19 | M19 |
| state | Current workflow node | varchar(120) | CharField | no | planned | — | C0622, C0624 | normalize and validate domain vocabulary | — | S | M19 | M19 | M19 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0625, C0626 | > 0 | — | S | M19 | M19 | M19 |

## E44 — scenario_definitions

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0628 | parse UUID | IX180 | S | M19 | never | M19 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0629 | UTC instant | — | S | M19 | never | M19 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0630, C0631, C0640 | resolve scoped parent | IX181 | S | M19 | never | M19 |
| code | code for scenario definitions | varchar(120) | CharField | no | explicit | — | C0632, C0633, C0640 | normalize and validate domain vocabulary | IX181 | S | M19 | never | M19 |
| revision | Sequential content generation | integer | IntegerField | no | explicit | — | C0634, C0635, C0640 | > 0 | IX181 | S | M19 | never | M19 |
| fixture_digest | fixture digest for scenario definitions | varchar(64) | CharField | no | explicit | — | C0636, C0637 | 64 lowercase hex characters | — | R | M19 | never | M19 |
| recipe | Synthetic fixture recipe key | varchar(120) | CharField | no | explicit | — | C0638, C0639 | normalize and validate domain vocabulary | — | S | M19 | never | M19 |

## E45 — simulation_results

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0641 | parse UUID | IX182 | S | M19 | never | M19 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0642 | UTC instant | — | S | M19 | never | M19 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0643, C0644 | resolve scoped parent | IX184 | S | M19 | never | M19 |
| run_id | run reference to simulation_runs | uuid | ForeignKey | no | explicit | simulation_runs.id | C0645, C0646, C0653 | resolve scoped parent | IX183 | S | M19 | never | M19 |
| checkpoint | checkpoint for simulation results | varchar(120) | CharField | no | explicit | — | C0647, C0648, C0653 | normalize and validate domain vocabulary | IX183 | S | M19 | never | M19 |
| expected | expected for simulation results | text | TextField | no | explicit | — | C0649, C0650 | minimize and validate text | — | S | M19 | never | M19 |
| observed | observed for simulation results | text | TextField | no | explicit | — | C0651, C0652 | minimize and validate text | — | S | M19 | never | M19 |

## E46 — report_receipts

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0654 | parse UUID | IX185 | R | M03 | never | M03 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0655, C0663 | UTC instant | — | R | M03 | never | M03 |
| org_id | Server-assigned tenant | uuid | ForeignKey | no | explicit | organizations.id | C0656, C0657 | resolve scoped parent | IX188 | R | M03 | never | M03 |
| report_id | report reference to reports | uuid | ForeignKey | no | explicit | reports.id | C0658, C0659, C0667 | resolve scoped parent | IX187, IX189 | R | M03 | never | M03 |
| verifier | Keyed receipt digest | varchar(64) | CharField | no | explicit | — | C0660, C0661, C0666 | 64 lowercase hex characters | IX186 | R | M03 | never | M03 |
| expires_at | expires at for report receipts | timestamptz | DateTimeField | no | explicit | — | C0662, C0663 | UTC instant | — | R | M03 | never | M03 |
| revoked_at | revoked at for report receipts | timestamptz | DateTimeField | yes | NULL | — | — | UTC instant | — | R | M03 | M03 | M03 |
| version | Optimistic edit generation | integer | IntegerField | no | 1 | — | C0664, C0665 | > 0 | — | R | M03 | M03 | M03 |

## E47 — consumer_receipts

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| id | Stable row identity | uuid | UUIDField | no | uuid4 | PK | C0668 | parse UUID | IX190 | I | M00 | never | M00 |
| created_at | UTC insertion instant | timestamptz | DateTimeField | no | UTC now | — | C0669 | UTC instant | — | I | M00 | never | M00 |
| event_id | event reference to outbox_events | uuid | ForeignKey | no | explicit | outbox_events.id | C0670, C0671, C0674 | resolve scoped parent | IX191 | I | M00 | never | M00 |
| consumer | consumer for consumer receipts | varchar(120) | CharField | no | explicit | — | C0672, C0673, C0674 | normalize and validate domain vocabulary | IX191 | I | M00 | never | M00 |

## E48 ? Hospital access grants

| Column | Meaning | PostgreSQL | Django | Null | Default | PK or FK | Constraints | Validation | Indexes | Class | Create | Update | Retention |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| id | Grant UUID | uuid | UUIDField | False | uuid4 | PK | C0675 | validate UTC instant or UUID by type | IX192 | C | M14 | never | M14 |
| created_at | Issuance instant | timestamptz | DateTimeField | False | UTC now |  | C0676, C0685 | validate UTC instant or UUID by type |  | C | M14 | never | M14 |
| hospital_id | Exact facility | uuid | ForeignKey | False | explicit | hospitals.id | C0677, C0678, C0684 | validate scoped parent | IX193 | C | M14 | never | M14 |
| membership_id | Authorized coordinator membership | uuid | ForeignKey | False | explicit | memberships.id | C0679, C0680, C0684 | validate scoped parent | IX193 | C | M14 | never | M14 |
| granted_by_id | Authorized issuer | uuid | ForeignKey | False | explicit | users.id | C0681, C0682 | validate scoped parent |  | C | M14 | never | M14 |
| revoked_at | Revocation instant | timestamptz | DateTimeField | True | NULL |  | C0685 | validate UTC instant or UUID by type |  | C | M14 | M14 | M14 |
| revoked_by_id | Authorized revoker | uuid | ForeignKey | True | NULL | users.id | C0683, C0685 | validate scoped parent |  | C | M14 | M14 | M14 |
