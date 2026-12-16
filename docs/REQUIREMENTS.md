# Requirements

**DRAFT — PENDING ARCHITECTURE APPROVAL**

The labels below support draft [traceability](TRACEABILITY_MATRIX.md).

## R1 — Scope

RESQBRIDGE is an intelligent road accident reporting and emergency coordination research prototype.

Its central concept is a Unified Incident Record (UIR), which connects witness reports, location observations, incident reconciliation, simulated emergency coordination, hospital readiness, structured handovers and workflow analytics.

The initial implementation targets a responsive web application with Progressive Web App capabilities, supporting English and Tamil.

Use synthetic data and simulated emergency workflows. No real emergency service integration is currently authorized.

## R2 — Report integrity

Preserve original witness reports and record corrections as addenda. Preserve provenance when linking reports to incidents. Links require human review and must be reversible.

## R3 — Offline reporting

Support offline report drafting and queued submission.

Generate a client report UUID before submission.

Persist queued reports in IndexedDB.

Retries must reuse the same client report identifier.

Distinguish these client states:

- Draft.
- Queued.
- Synchronizing.
- Server received.
- Failed.
- Expired.

A locally saved or queued report must never be represented as successfully delivered.

A server receipt must never be represented as confirmation of emergency responder dispatch.

Offline delivery is not guaranteed.

## R4 — AI assistance

AI is an optional assistive capability.

Permitted prototype functions include transcription, translation, structured information extraction and human-reviewed suggestions.

AI must not independently diagnose medical conditions, dispatch responders, assign real volunteers or issue authoritative emergency decisions.

AI failure must not prevent the core reporting workflow.

Use mock, disabled or appropriately approved AI providers.

## R5 — Simulated coordination

Use synthetic data.

Maintain separate simulation storage and configuration.

Disable real emergency communication and external dispatch adapters in the prototype.

Clearly label simulated interfaces and outcomes.

Invalid simulation configuration must fail safely.

No simulation operation may contact real emergency responders.

Volunteer tasks are simulated. General first-response guidance uses approved static content only.

## R6 — Access and privacy

Use server-side authorization, least privilege, secure session management, CSRF protection, input validation, organization-level access controls and audit trails.

Do not expose sensitive information through public APIs or logs.

Anonymous report receipt access must use an appropriately protected receipt mechanism.

Detailed actor permissions, tenant assignment, receipt authorization and data retention rules require further specification.

## R7 — Integration

Follow the [communication model](API_CONTRACTS.md) and [data ownership rules](DATABASE_SCHEMA.md).

## Functional requirements by module

Each item states a required capability in the proposal. The [matrix](TRACEABILITY_MATRIX.md) links each item to a measurable outcome and its module specification.

| Requirement | Proposed behavior |
|---|---|
| FR-M00-001 | Establish the backend and frontend project foundations. Both builds finish with identical resolved versions. |
| FR-M00-002 | Configure Django, React, TypeScript and Vite. The typed client renders the backend result without a connection error. |
| FR-M00-003 | Establish Docker Compose services. All required services reach their declared health states. |
| FR-M00-004 | Configure PostgreSQL and PostGIS connectivity. PostgreSQL responds and PostGIS matches the verified lock target. |
| FR-M00-005 | Establish environment configuration and dependency management. Unsafe startup is rejected and only the isolated build becomes ready. |
| FR-M00-006 | Configure testing, linting, formatting and CI. Foundational tests, formatting and type checks pass first and the violation fails CI. |
| FR-M00-007 | Establish shared API error handling and request identifiers. One request ID correlates the structured response and redacted log. |
| FR-M00-008 | Establish shared transactional outbox infrastructure. Only the committed event appears in the outbox. |
| FR-M00-009 | Establish simulation-only configuration safeguards. Startup or activation fails with zero outbound calls. |
| FR-M00-010 | Provide application liveness and readiness checks. Liveness remains observable and readiness reports unavailable. |
| FR-M01-001 | User authentication and logout. Only the valid login creates access and logout removes it. |
| FR-M01-002 | Secure session management. The read exposes no protected data. |
| FR-M01-003 | Organization and membership management. Only active memberships grant scoped visibility. |
| FR-M01-004 | Role-based and object-level authorization. Access is denied with no mutation. |
| FR-M01-005 | Account activation and deactivation. The inactive identity cannot perform it. |
| FR-M01-006 | CSRF protection. The server rejects it before persistence. |
| FR-M01-007 | Authentication expiry handling. The client requests renewed access without reporting success. |
| FR-M02-001 | Security event recording. A security event records the denial without sensitive input. |
| FR-M02-002 | Business audit event recording. The original audit event remains unchanged. |
| FR-M02-003 | Request correlation. Both views reference the same request identifier. |
| FR-M02-004 | Input protection and security middleware. Middleware or server validation rejects it without relying on the form. |
| FR-M02-005 | Rate-limiting policy. Excess requests receive the policy response. |
| FR-M02-006 | Sensitive information redaction. No marker appears in captured logs. |
| FR-M02-007 | Authorized audit queries. Only the scoped auditor receives matching rows. |
| FR-M02-008 | Security configuration validation. Configuration validation reports the invalid policy before use. |
| FR-M03-001 | Accessible accident report form. One report is accepted and its receipt is reachable. |
| FR-M03-002 | English and Tamil reporting interfaces. Labels change and entered values remain intact. |
| FR-M03-003 | Report description and estimated victim count. The first response contains a structured error and only the correction persists. |
| FR-M03-004 | Capture of reported location and uncertainty. The reported uncertainty survives retrieval. |
| FR-M03-005 | Capture of witness-reported hazard observations. The original wording remains attributed to the witness. |
| FR-M03-006 | Unique client report identifier. Exactly one original report exists. |
| FR-M03-007 | Server receipt generation. Only the response shows server receipt and neither view claims dispatch. |
| FR-M03-008 | Optional synthetic attachments. Only the attached report references that artifact. |
| FR-M03-009 | Report correction through addenda. The original is unchanged and one linked addendum appears. |
| FR-M03-010 | Protected anonymous receipt access. Only the authorized request reveals the receipt. |
| FR-M04-001 | Validate geographic coordinates. Both invalid inputs are rejected. |
| FR-M04-002 | Preserve location source and accuracy. Source and uncertainty remain visible. |
| FR-M04-003 | Support manually selected locations. A manual observation is accepted with its source. |
| FR-M04-004 | Represent uncertain or incomplete locations. Reporting remains possible with no invented point. |
| FR-M04-005 | Normalize location observations. The normalized result is stable and the original is retained. |
| FR-M04-006 | Support authorized correction and resolution. Only the reviewed correction is recorded with its original reference. |
| FR-M04-007 | Provide location information to incident reconciliation. Its source and uncertainty match the reviewed observation. |
| FR-M05-001 | IndexedDB-backed report drafts. The original draft reopens with its content intact. |
| FR-M05-002 | Persistent submission queue. One queued item retains its original UUID. |
| FR-M05-003 | Synchronization lifecycle. Each of the six states has a distinct visible label. |
| FR-M05-004 | Retry handling. Every attempt carries the original UUID. |
| FR-M05-005 | Duplicate submission prevention. The receipt refers to one original report. |
| FR-M05-006 | Interrupted synchronization recovery. Recovery finds the existing report without duplicating it. |
| FR-M05-007 | Expired-session handling. Replay pauses without marking success or bypassing authorization. |
| FR-M05-008 | Local data expiry and deletion. Expired content is removed under policy and cannot be sent. |
| FR-M05-009 | Clear offline and server receipt indicators. No queued item claims delivery and no privileged dashboard is cached. |
| FR-M06-001 | Optional voice transcription. A draft transcript refers to the clip. |
| FR-M06-002 | Optional translation. The review view retains both source and draft. |
| FR-M06-003 | Structured information extraction. Candidate values appear without changing the source. |
| FR-M06-004 | Source-linked suggestions. The draft label and source are visible. |
| FR-M06-005 | Human review and rejection. Both outcomes are distinct and no incident decision changes. |
| FR-M06-006 | Provider abstraction. The review workflow consumes the same suggestion interface. |
| FR-M06-007 | Mock and disabled provider support. Reporting succeeds with zero provider calls. |
| FR-M06-008 | AI failure handling. A failed job is visible and manual reporting still succeeds. |
| FR-M06-009 | AI suggestion auditing. The decision is attributable without exposing raw input. |
| FR-M07-001 | Establish the Unified Incident Record. A single incident identity anchors the UIR. |
| FR-M07-002 | Generate possible duplicate-report candidates. A candidate appears without an automatic merge. |
| FR-M07-003 | Support authorized human-reviewed report linking. Both links resolve to the same incident. |
| FR-M07-004 | Preserve report provenance. Both originals and their source references remain intact. |
| FR-M07-005 | Support reversible linking and unlinking. Only that active link disappears and its history remains. |
| FR-M07-006 | Manage incident lifecycle. Incident state remains unchanged. |
| FR-M07-007 | Maintain incident event history. Both actions remain distinguishable in history. |
| FR-M07-008 | Provide incident information to downstream modules. The view contains authorized references without changing constituent records. |
| FR-M08-001 | Record reported scene hazards. Both are independently retrievable. |
| FR-M08-002 | Preserve observation sources and timestamps. Source and original timestamp remain intact. |
| FR-M08-003 | Distinguish reported and reviewed information. Only the reviewed observation bears the review label. |
| FR-M08-004 | Support authorized correction. Correction history remains linked to the original. |
| FR-M08-005 | Present hazard information to authorized simulated coordinators. Only the authorized view returns hazards. |
| FR-M08-006 | Optionally consume reviewed AI suggestions when M06 becomes available. Manual review succeeds without an AI call. |
| FR-M09-001 | Maintain separate synthetic victim records within incidents. Two distinct records are returned. |
| FR-M09-002 | Record non-diagnostic observations. Only the second history gains the observation. |
| FR-M09-003 | Preserve observation history. Both observations remain traceable in order. |
| FR-M09-004 | Associate records with authorized simulated workflows. The inconsistent reference is rejected. |
| FR-M09-005 | Support structured handover preparation. The summary contains only that victim’s authorized observations. |
| FR-M09-006 | Protect victim information from unauthorized access. No victim data is returned. |
| FR-M10-001 | Present approved static safety information. Only the approved article appears. |
| FR-M10-002 | Support English and Tamil content. Available approved text displays and missing text is explicitly identified. |
| FR-M10-003 | Maintain content versions and approval metadata. Both versions retain their respective approval records. |
| FR-M10-004 | Make prototype limitations explicit. Prototype limitations are visible before content is used. |
| FR-M10-005 | Direct real emergencies toward official emergency services. Both direct real emergencies to official services without initiating contact. |
| FR-M10-006 | Provide approved cached content where appropriate. Only content approved for caching is visible. |
| FR-M11-001 | Simulated adult volunteer registration. Only the adult fixture can progress to verification. |
| FR-M11-002 | Qualification and verification records. The profile remains ineligible. |
| FR-M11-003 | Administrative approval. Only the administrative action succeeds. |
| FR-M11-004 | Volunteer availability. The profile leaves the eligible list. |
| FR-M11-005 | Simulated task assignment. Only the verified available profile receives a synthetic task and no real notification occurs. |
| FR-M11-006 | Task acknowledgement and cancellation. Both actions appear in the audit trail. |
| FR-M11-007 | Verification expiry and suspension. Neither can receive assignments. |
| FR-M12-001 | Authorized incident dashboard. Only the authorized session sees scoped incidents. |
| FR-M12-002 | Incident review queue. Incident review works with no downstream calls. |
| FR-M12-003 | Search and filtering. No matching entry or count leaks. |
| FR-M12-004 | Review of report provenance. Sources remain visible and distinct from verified information. |
| FR-M12-005 | Human-reviewed coordination decisions. The actor is attributable and other domains remain unchanged. |
| FR-M12-006 | Incident timeline visualization. Timeline order matches event history. |
| FR-M12-007 | Simulated workflow monitoring. All three have distinguishable labels. |
| FR-M12-008 | Recording decision rationale. The stored rationale matches the reviewer’s input. |
| FR-M13-001 | Synthetic emergency resource registry. The registry labels the resource as simulated. |
| FR-M13-002 | Resource availability tracking. The current view reflects the last accepted change. |
| FR-M13-003 | Simulated assignment creation. One simulated assignment exists and no real resource is contacted. |
| FR-M13-004 | Assignment reservation and acknowledgement. Reservation and acknowledgement remain distinct. |
| FR-M13-005 | Assignment lifecycle management. The previous valid state is retained. |
| FR-M13-006 | Concurrent reservation protection. Exactly one conflicting reservation succeeds. |
| FR-M13-007 | Resource status history. Both changes identify the responsible actor. |
| FR-M14-001 | Synthetic hospital registry. Every entry is visibly synthetic. |
| FR-M14-002 | Hospital capability records. Only that hospital lists the capability. |
| FR-M14-003 | Simulated readiness updates. The new snapshot identifies the authorized actor. |
| FR-M14-004 | Availability freshness indicators. Stale and unknown are labeled separately and neither implies confirmed capacity. |
| FR-M14-005 | Authorized hospital coordinator access. The update is denied. |
| FR-M14-006 | Readiness history. Both remain in chronological history. |
| FR-M14-007 | Read-only readiness information for authorized downstream workflows. The view returns scoped data and offers no mutation. |
| FR-M15-001 | Prepare structured synthetic handover records. No transmission occurs during preparation. |
| FR-M15-002 | Reference incident and victim records. The invalid handover is rejected. |
| FR-M15-003 | Reference simulated resource assignments. The inconsistent draft cannot be sent. |
| FR-M15-004 | Associate the intended synthetic hospital. The unintended recipient receives no content. |
| FR-M15-005 | Version handover content. The prior version is still retrievable. |
| FR-M15-006 | Record simulated sending and acknowledgement. Failure stays visible and sending alone never implies acknowledgement. |
| FR-M15-007 | Preserve amendment history. Both amendments link to their earlier versions. |
| FR-M16-001 | Internal simulated message creation. Only one message is queued. |
| FR-M16-002 | Simulated delivery processing. Sent and delivered appear separately with zero real calls. |
| FR-M16-003 | Delivery attempt recording. Both attempts are retained. |
| FR-M16-004 | Acknowledgement tracking. One logical acknowledgement is visible. |
| FR-M16-005 | Retry and failure handling. Failure remains visible without a false success. |
| FR-M16-006 | Message lifecycle management. Queued, sent, delivered, acknowledged and failed each have distinct labels. |
| FR-M16-007 | Integration with the foundational M00 outbox. One logical message exists and no external channel was used. |
| FR-M17-001 | Define integration adapter interfaces. Each exposes the approved interface. |
| FR-M17-002 | Provide mock integration implementations. All synthetic calls finish without real network access. |
| FR-M17-003 | Validate external payload formats. Validation fails before invocation. |
| FR-M17-004 | Maintain integration configuration metadata. Activation is refused and mock mode remains isolated. |
| FR-M17-005 | Record synthetic integration attempts. An attempt references its mock context without secrets. |
| FR-M17-006 | Support timeout and failure simulation. Each returns the corresponding controlled failure. |
| FR-M17-007 | Provide integration health information. Health identifies the mock and never claims official verification. |
| FR-M18-001 | Aggregate synthetic incident statistics. Count matches two then zero with no fabricated data. |
| FR-M18-002 | Analyze simulated workflow durations. Computed durations match the known intervals. |
| FR-M18-003 | Report duplicate reconciliation outcomes. Results match the approved fixture definitions. |
| FR-M18-004 | Report communication failure statistics. The failure count equals one. |
| FR-M18-005 | Analyze simulated coordination performance. Its label explicitly limits it to synthetic performance. |
| FR-M18-006 | Provide authorized dashboard visualizations. Only authorized aggregates appear without personal details or victim locations. |
| FR-M18-007 | Preserve metric definitions and limitations. Definition and limitations are available for every displayed metric. |
| FR-M19-001 | Define synthetic accident scenarios. The expected checkpoints agree across runs. |
| FR-M19-002 | Execute controlled workflow simulations. Execution stops before any outbound action. |
| FR-M19-003 | Simulate duplicate reports. The result records observed and expected report counts separately. |
| FR-M19-004 | Simulate connectivity interruptions. The run captures queued and resumed states. |
| FR-M19-005 | Simulate resource reservation conflicts. The observed conflict outcome is recorded against the expected one. |
| FR-M19-006 | Simulate stale hospital readiness. The result records whether stale information was labeled. |
| FR-M19-007 | Simulate communication failures. Failure is observable and zero real contacts occur. |
| FR-M19-008 | Record scenario outcomes. Each result belongs to its own run. |
| FR-M19-009 | Compare expected and actual prototype behavior. The comparison exposes both values and flags the difference. |
| FR-M19-010 | Support reproducible demonstration runs. The fixture reproduces the outcome and the non-simulation sentinel remains unchanged. |

## Step 2.4.3 — database proposal

The [field dictionary](database/FIELD_SPECIFICATIONS.md) and [database checks](database/DATABASE_TEST_SPECIFICATIONS.md) refine existing FRs without changing identifiers. Additional persistence proposals require approval in the [change register](database/SCHEMA_CHANGE_REGISTER.md).
