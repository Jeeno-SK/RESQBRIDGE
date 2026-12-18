# Test plan

**DRAFT — PENDING ARCHITECTURE APPROVAL**

Use synthetic data only. Proposed tools are pytest and pytest-django, Vitest and Playwright. Apply the test categories in [AGENTS.md](../AGENTS.md) to each module.

## Draft checks

- **T1** — Review a synthetic UIR across reporting, location, reconciliation, coordination, readiness, handover and analytics. Check English and Tamil in the responsive PWA.
- **T2** — Add a correction and reverse a human-reviewed link. Verify that the original, addendum and provenance remain available.
- **T3** — Disconnect, queue and retry with the same UUID. Check all six client states, duplicate handling and the distinction between local save, receipt and dispatch.
- **T4** — Disable AI and verify core reporting still works. Check human review and prohibit autonomous decisions.
- **T5** — Use synthetic scenarios only. Check labels, static guidance, simulated tasks, separate storage and disabled real communications. Invalid configuration must fail safely.
- **T6** — Check session and CSRF controls, organization boundaries, anonymous receipt access, input validation, audit trails and sensitive data exposure.
- **T7** — Compare generated types with approved OpenAPI. Check versioned JSON, UUIDs, UTC, structured errors, owner-mediated writes and transactional outbox behavior.

These are review targets. The proposed cases below require approved fixtures and execution evidence. No application tests have run.

## Module verification proposals

Use synthetic data. Each test passes only if its entire expected result holds. Repeat applicable access checks outside organization scope, replay consumed events and confirm zero real outbound contact. Check M00 isolation before any communication scenario. M03 and M08 must pass with M06 absent. Exercise M12 without M13, M14 or M16. No application tests have run.

| Module | Test | Exercise | Criterion | Expected result |
|---|---|---|---|---|
| [M00](modules/M00-infrastructure.md) | TC-M00-001 | Build twice from clean checkouts with the same locks | AC-M00-001 | Both builds finish with identical resolved versions |
| [M00](modules/M00-infrastructure.md) | TC-M00-002 | Launch Django and Vite and request health from React | AC-M00-002 | The typed client renders the backend result without a connection error |
| [M00](modules/M00-infrastructure.md) | TC-M00-003 | Start Compose against an empty test environment | AC-M00-003 | All required services reach their declared health states |
| [M00](modules/M00-infrastructure.md) | TC-M00-004 | Open a database connection and query the extension version | AC-M00-004 | PostgreSQL responds and PostGIS matches the verified lock target |
| [M00](modules/M00-infrastructure.md) | TC-M00-005 | Load an unsafe simulation setting then a valid isolated environment | AC-M00-005 | Unsafe startup is rejected and only the isolated build becomes ready |
| [M00](modules/M00-infrastructure.md) | TC-M00-006 | Run CI on the clean fixture then introduce a lint violation | AC-M00-006 | Foundational tests, formatting and type checks pass first and the violation fails CI |
| [M00](modules/M00-infrastructure.md) | TC-M00-007 | Trigger a validation error through the client | AC-M00-007 | One request ID correlates the structured response and redacted log |
| [M00](modules/M00-infrastructure.md) | TC-M00-008 | Commit one event and roll back another | AC-M00-008 | Only the committed event appears in the outbox |
| [M00](modules/M00-infrastructure.md) | TC-M00-009 | Request real delivery in prototype configuration | AC-M00-009 | Startup or activation fails with zero outbound calls |
| [M00](modules/M00-infrastructure.md) | TC-M00-010 | Disconnect the test database while the process runs | AC-M00-010 | Liveness remains observable and readiness reports unavailable |
| [M01](modules/M01-identity.md) | TC-M01-001 | Sign in with valid and invalid fixtures then log out | AC-M01-001 | Only the valid login creates access and logout removes it |
| [M01](modules/M01-identity.md) | TC-M01-002 | Expire a session before a protected read | AC-M01-002 | The read exposes no protected data |
| [M01](modules/M01-identity.md) | TC-M01-003 | Move between two synthetic organization contexts | AC-M01-003 | Only active memberships grant scoped visibility |
| [M01](modules/M01-identity.md) | TC-M01-004 | Request another organization’s object with a valid session | AC-M01-004 | Access is denied with no mutation |
| [M01](modules/M01-identity.md) | TC-M01-005 | Deactivate an active account then try a protected operation | AC-M01-005 | The inactive identity cannot perform it |
| [M01](modules/M01-identity.md) | TC-M01-006 | Submit a session write without valid CSRF proof | AC-M01-006 | The server rejects it before persistence |
| [M01](modules/M01-identity.md) | TC-M01-007 | Expire a session during a form submission | AC-M01-007 | The client requests renewed access without reporting success |
| [M02](modules/M02-security-audit.md) | TC-M02-001 | Attempt an unauthorized change | AC-M02-001 | A security event records the denial without sensitive input |
| [M02](modules/M02-security-audit.md) | TC-M02-002 | Record an approved business action then try an ordinary-user edit | AC-M02-002 | The original audit event remains unchanged |
| [M02](modules/M02-security-audit.md) | TC-M02-003 | Trace an action across request and audit views | AC-M02-003 | Both views reference the same request identifier |
| [M02](modules/M02-security-audit.md) | TC-M02-004 | Send invalid input directly to the server | AC-M02-004 | Middleware or server validation rejects it without relying on the form |
| [M02](modules/M02-security-audit.md) | TC-M02-005 | Exceed the configured synthetic request allowance | AC-M02-005 | Excess requests receive the policy response |
| [M02](modules/M02-security-audit.md) | TC-M02-006 | Insert synthetic sensitive markers in a rejected form | AC-M02-006 | No marker appears in captured logs |
| [M02](modules/M02-security-audit.md) | TC-M02-007 | Query audit history as an auditor and an ordinary user | AC-M02-007 | Only the scoped auditor receives matching rows |
| [M02](modules/M02-security-audit.md) | TC-M02-008 | Load an invalid security policy fixture | AC-M02-008 | Configuration validation reports the invalid policy before use |
| [M03](modules/M03-witness-reporting.md) | TC-M03-001 | Complete a valid form using only the keyboard with AI disabled | AC-M03-001 | One report is accepted and its receipt is reachable |
| [M03](modules/M03-witness-reporting.md) | TC-M03-002 | Switch a populated form between English and Tamil | AC-M03-002 | Labels change and entered values remain intact |
| [M03](modules/M03-witness-reporting.md) | TC-M03-003 | Submit a negative victim estimate then correct it | AC-M03-003 | The first response contains a structured error and only the correction persists |
| [M03](modules/M03-witness-reporting.md) | TC-M03-004 | Submit an uncertain location | AC-M03-004 | The reported uncertainty survives retrieval |
| [M03](modules/M03-witness-reporting.md) | TC-M03-005 | Submit a reported hazard | AC-M03-005 | The original wording remains attributed to the witness |
| [M03](modules/M03-witness-reporting.md) | TC-M03-006 | Replay a submission concurrently with the same client UUID | AC-M03-006 | Exactly one original report exists |
| [M03](modules/M03-witness-reporting.md) | TC-M03-007 | Compare local save and successful server response | AC-M03-007 | Only the response shows server receipt and neither view claims dispatch |
| [M03](modules/M03-witness-reporting.md) | TC-M03-008 | Submit with and without a permitted synthetic attachment | AC-M03-008 | Only the attached report references that artifact |
| [M03](modules/M03-witness-reporting.md) | TC-M03-009 | Append a correction and compare original content | AC-M03-009 | The original is unchanged and one linked addendum appears |
| [M03](modules/M03-witness-reporting.md) | TC-M03-010 | Read a receipt with valid proof then without proof | AC-M03-010 | Only the authorized request reveals the receipt |
| [M04](modules/M04-location-resolution.md) | TC-M04-001 | Submit out-of-range latitude and longitude | AC-M04-001 | Both invalid inputs are rejected |
| [M04](modules/M04-location-resolution.md) | TC-M04-002 | Normalize a sourced observation with accuracy | AC-M04-002 | Source and uncertainty remain visible |
| [M04](modules/M04-location-resolution.md) | TC-M04-003 | Deny geolocation and select a point manually | AC-M04-003 | A manual observation is accepted with its source |
| [M04](modules/M04-location-resolution.md) | TC-M04-004 | Submit an incomplete location without coordinates | AC-M04-004 | Reporting remains possible with no invented point |
| [M04](modules/M04-location-resolution.md) | TC-M04-005 | Normalize the same observation twice | AC-M04-005 | The normalized result is stable and the original is retained |
| [M04](modules/M04-location-resolution.md) | TC-M04-006 | Correct a location as a reviewer then try an unauthorized edit | AC-M04-006 | Only the reviewed correction is recorded with its original reference |
| [M04](modules/M04-location-resolution.md) | TC-M04-007 | Read a resolution through the reconciliation selector | AC-M04-007 | Its source and uncertainty match the reviewed observation |
| [M05](modules/M05-offline-sync.md) | TC-M05-001 | Save an IndexedDB draft and reload | AC-M05-001 | The original draft reopens with its content intact |
| [M05](modules/M05-offline-sync.md) | TC-M05-002 | Queue offline then restart the client | AC-M05-002 | One queued item retains its original UUID |
| [M05](modules/M05-offline-sync.md) | TC-M05-003 | Exercise draft, queue, sync, receipt, failure and expiry paths | AC-M05-003 | Each of the six states has a distinct visible label |
| [M05](modules/M05-offline-sync.md) | TC-M05-004 | Retry after a transient error | AC-M05-004 | Every attempt carries the original UUID |
| [M05](modules/M05-offline-sync.md) | TC-M05-005 | Replay an acknowledged submission | AC-M05-005 | The receipt refers to one original report |
| [M05](modules/M05-offline-sync.md) | TC-M05-006 | Interrupt after server commit and resume | AC-M05-006 | Recovery finds the existing report without duplicating it |
| [M05](modules/M05-offline-sync.md) | TC-M05-007 | Expire authorization during replay | AC-M05-007 | Replay pauses without marking success or bypassing authorization |
| [M05](modules/M05-offline-sync.md) | TC-M05-008 | Advance the fixture clock past approved expiry and run cleanup | AC-M05-008 | Expired content is removed under policy and cannot be sent |
| [M05](modules/M05-offline-sync.md) | TC-M05-009 | Compare queued and received views while offline | AC-M05-009 | No queued item claims delivery and no privileged dashboard is cached |
| [M06](modules/M06-ai-assistance.md) | TC-M06-001 | Transcribe a synthetic clip with the mock provider | AC-M06-001 | A draft transcript refers to the clip |
| [M06](modules/M06-ai-assistance.md) | TC-M06-002 | Translate a Tamil fixture into English | AC-M06-002 | The review view retains both source and draft |
| [M06](modules/M06-ai-assistance.md) | TC-M06-003 | Extract fields from a synthetic description | AC-M06-003 | Candidate values appear without changing the source |
| [M06](modules/M06-ai-assistance.md) | TC-M06-004 | Inspect a pending suggestion alongside reviewed information | AC-M06-004 | The draft label and source are visible |
| [M06](modules/M06-ai-assistance.md) | TC-M06-005 | Accept one suggestion and reject another as reviewer | AC-M06-005 | Both outcomes are distinct and no incident decision changes |
| [M06](modules/M06-ai-assistance.md) | TC-M06-006 | Swap the mock provider for an approved test substitute | AC-M06-006 | The review workflow consumes the same suggestion interface |
| [M06](modules/M06-ai-assistance.md) | TC-M06-007 | Disable all providers and submit a report | AC-M06-007 | Reporting succeeds with zero provider calls |
| [M06](modules/M06-ai-assistance.md) | TC-M06-008 | Simulate a provider timeout | AC-M06-008 | A failed job is visible and manual reporting still succeeds |
| [M06](modules/M06-ai-assistance.md) | TC-M06-009 | Review a suggestion and inspect the audit trail | AC-M06-009 | The decision is attributable without exposing raw input |
| [M07](modules/M07-incident-reconciliation.md) | TC-M07-001 | Create an incident from a reviewed report | AC-M07-001 | A single incident identity anchors the UIR |
| [M07](modules/M07-incident-reconciliation.md) | TC-M07-002 | Generate a likely match between two reports | AC-M07-002 | A candidate appears without an automatic merge |
| [M07](modules/M07-incident-reconciliation.md) | TC-M07-003 | Approve two report links to one incident | AC-M07-003 | Both links resolve to the same incident |
| [M07](modules/M07-incident-reconciliation.md) | TC-M07-004 | Compare originals before and after reconciliation | AC-M07-004 | Both originals and their source references remain intact |
| [M07](modules/M07-incident-reconciliation.md) | TC-M07-005 | Reverse one incorrect association | AC-M07-005 | Only that active link disappears and its history remains |
| [M07](modules/M07-incident-reconciliation.md) | TC-M07-006 | Try an unauthorized incident transition | AC-M07-006 | Incident state remains unchanged |
| [M07](modules/M07-incident-reconciliation.md) | TC-M07-007 | Inspect the timeline after link and unlink | AC-M07-007 | Both actions remain distinguishable in history |
| [M07](modules/M07-incident-reconciliation.md) | TC-M07-008 | Read an incident from a downstream selector | AC-M07-008 | The view contains authorized references without changing constituent records |
| [M08](modules/M08-hazard-intelligence.md) | TC-M08-001 | Record two conflicting observations | AC-M08-001 | Both are independently retrievable |
| [M08](modules/M08-hazard-intelligence.md) | TC-M08-002 | Inspect a recorded observation after review | AC-M08-002 | Source and original timestamp remain intact |
| [M08](modules/M08-hazard-intelligence.md) | TC-M08-003 | Compare reported and reviewed hazards | AC-M08-003 | Only the reviewed observation bears the review label |
| [M08](modules/M08-hazard-intelligence.md) | TC-M08-004 | Correct a report as an authorized reviewer | AC-M08-004 | Correction history remains linked to the original |
| [M08](modules/M08-hazard-intelligence.md) | TC-M08-005 | Open the coordinator view inside and outside scope | AC-M08-005 | Only the authorized view returns hazards |
| [M08](modules/M08-hazard-intelligence.md) | TC-M08-006 | Disable M06 and repeat manual hazard review | AC-M08-006 | Manual review succeeds without an AI call |
| [M09](modules/M09-victim-management.md) | TC-M09-001 | Create two synthetic victims in one incident | AC-M09-001 | Two distinct records are returned |
| [M09](modules/M09-victim-management.md) | TC-M09-002 | Add an observation to the second record | AC-M09-002 | Only the second history gains the observation |
| [M09](modules/M09-victim-management.md) | TC-M09-003 | Append a later observation | AC-M09-003 | Both observations remain traceable in order |
| [M09](modules/M09-victim-management.md) | TC-M09-004 | Attempt association with another incident’s record | AC-M09-004 | The inconsistent reference is rejected |
| [M09](modules/M09-victim-management.md) | TC-M09-005 | Read a handover summary for one victim | AC-M09-005 | The summary contains only that victim’s authorized observations |
| [M09](modules/M09-victim-management.md) | TC-M09-006 | Request a victim outside the caller’s scope | AC-M09-006 | No victim data is returned |
| [M10](modules/M10-guidance.md) | TC-M10-001 | Publish an approved and an unapproved fixture | AC-M10-001 | Only the approved article appears |
| [M10](modules/M10-guidance.md) | TC-M10-002 | Request English and Tamil including a missing translation | AC-M10-002 | Available approved text displays and missing text is explicitly identified |
| [M10](modules/M10-guidance.md) | TC-M10-003 | Replace an approved version and inspect history | AC-M10-003 | Both versions retain their respective approval records |
| [M10](modules/M10-guidance.md) | TC-M10-004 | Open the guidance view directly | AC-M10-004 | Prototype limitations are visible before content is used |
| [M10](modules/M10-guidance.md) | TC-M10-005 | Inspect the emergency notice in both languages | AC-M10-005 | Both direct real emergencies to official services without initiating contact |
| [M10](modules/M10-guidance.md) | TC-M10-006 | Open the cache offline with an unapproved fixture | AC-M10-006 | Only content approved for caching is visible |
| [M11](modules/M11-volunteer-coordination.md) | TC-M11-001 | Register synthetic adult and underage fixtures | AC-M11-001 | Only the adult fixture can progress to verification |
| [M11](modules/M11-volunteer-coordination.md) | TC-M11-002 | Omit required verification evidence | AC-M11-002 | The profile remains ineligible |
| [M11](modules/M11-volunteer-coordination.md) | TC-M11-003 | Approve a profile as an administrator and try an ordinary-user approval | AC-M11-003 | Only the administrative action succeeds |
| [M11](modules/M11-volunteer-coordination.md) | TC-M11-004 | Mark a verified profile unavailable | AC-M11-004 | The profile leaves the eligible list |
| [M11](modules/M11-volunteer-coordination.md) | TC-M11-005 | Assign a simulated task and attempt an unverified assignment | AC-M11-005 | Only the verified available profile receives a synthetic task and no real notification occurs |
| [M11](modules/M11-volunteer-coordination.md) | TC-M11-006 | Acknowledge one task and cancel another | AC-M11-006 | Both actions appear in the audit trail |
| [M11](modules/M11-volunteer-coordination.md) | TC-M11-007 | Expire one profile and suspend another | AC-M11-007 | Neither can receive assignments |
| [M12](modules/M12-dispatch-center.md) | TC-M12-001 | Open the dashboard with and without authorization | AC-M12-001 | Only the authorized session sees scoped incidents |
| [M12](modules/M12-dispatch-center.md) | TC-M12-002 | Load the review queue without M13, M14 or M16 | AC-M12-002 | Incident review works with no downstream calls |
| [M12](modules/M12-dispatch-center.md) | TC-M12-003 | Search for a known out-of-organization incident | AC-M12-003 | No matching entry or count leaks |
| [M12](modules/M12-dispatch-center.md) | TC-M12-004 | Inspect linked reports from a candidate incident | AC-M12-004 | Sources remain visible and distinct from verified information |
| [M12](modules/M12-dispatch-center.md) | TC-M12-005 | Record a human decision and compare source records | AC-M12-005 | The actor is attributable and other domains remain unchanged |
| [M12](modules/M12-dispatch-center.md) | TC-M12-006 | Display a fixture with ordered incident events | AC-M12-006 | Timeline order matches event history |
| [M12](modules/M12-dispatch-center.md) | TC-M12-007 | Compare reported, verified and simulated entries | AC-M12-007 | All three have distinguishable labels |
| [M12](modules/M12-dispatch-center.md) | TC-M12-008 | Retrieve a recorded decision | AC-M12-008 | The stored rationale matches the reviewer’s input |
| [M13](modules/M13-resource-coordination.md) | TC-M13-001 | Register a synthetic resource | AC-M13-001 | The registry labels the resource as simulated |
| [M13](modules/M13-resource-coordination.md) | TC-M13-002 | Change availability and reload | AC-M13-002 | The current view reflects the last accepted change |
| [M13](modules/M13-resource-coordination.md) | TC-M13-003 | Create an assignment from a reviewed decision | AC-M13-003 | One simulated assignment exists and no real resource is contacted |
| [M13](modules/M13-resource-coordination.md) | TC-M13-004 | Reserve and then acknowledge a fixture assignment | AC-M13-004 | Reservation and acknowledgement remain distinct |
| [M13](modules/M13-resource-coordination.md) | TC-M13-005 | Attempt an invalid lifecycle transition | AC-M13-005 | The previous valid state is retained |
| [M13](modules/M13-resource-coordination.md) | TC-M13-006 | Race two reservations for one available resource | AC-M13-006 | Exactly one conflicting reservation succeeds |
| [M13](modules/M13-resource-coordination.md) | TC-M13-007 | Read history after reservation and release | AC-M13-007 | Both changes identify the responsible actor |
| [M14](modules/M14-hospital-readiness.md) | TC-M14-001 | Open a hospital registry fixture | AC-M14-001 | Every entry is visibly synthetic |
| [M14](modules/M14-hospital-readiness.md) | TC-M14-002 | Attach a capability to one hospital | AC-M14-002 | Only that hospital lists the capability |
| [M14](modules/M14-hospital-readiness.md) | TC-M14-003 | Update readiness as a coordinator | AC-M14-003 | The new snapshot identifies the authorized actor |
| [M14](modules/M14-hospital-readiness.md) | TC-M14-004 | Age a snapshot and compare with unknown availability | AC-M14-004 | Stale and unknown are labeled separately and neither implies confirmed capacity |
| [M14](modules/M14-hospital-readiness.md) | TC-M14-005 | Attempt an update outside the coordinator’s organization | AC-M14-005 | The update is denied |
| [M14](modules/M14-hospital-readiness.md) | TC-M14-006 | Submit two valid snapshots | AC-M14-006 | Both remain in chronological history |
| [M14](modules/M14-hospital-readiness.md) | TC-M14-007 | Read readiness through a downstream view | AC-M14-007 | The view returns scoped data and offers no mutation |
| [M15](modules/M15-hospital-handover.md) | TC-M15-001 | Prepare a synthetic draft | AC-M15-001 | No transmission occurs during preparation |
| [M15](modules/M15-hospital-handover.md) | TC-M15-002 | Mix a victim and unrelated incident | AC-M15-002 | The invalid handover is rejected |
| [M15](modules/M15-hospital-handover.md) | TC-M15-003 | Reference an unrelated assignment | AC-M15-003 | The inconsistent draft cannot be sent |
| [M15](modules/M15-hospital-handover.md) | TC-M15-004 | Request the record as a different hospital | AC-M15-004 | The unintended recipient receives no content |
| [M15](modules/M15-hospital-handover.md) | TC-M15-005 | Amend a prepared version | AC-M15-005 | The prior version is still retrievable |
| [M15](modules/M15-hospital-handover.md) | TC-M15-006 | Simulate failure then send successfully and acknowledge separately | AC-M15-006 | Failure stays visible and sending alone never implies acknowledgement |
| [M15](modules/M15-hospital-handover.md) | TC-M15-007 | Compare history after two amendments | AC-M15-007 | Both amendments link to their earlier versions |
| [M16](modules/M16-communications.md) | TC-M16-001 | Create a simulated message twice from one event | AC-M16-001 | Only one message is queued |
| [M16](modules/M16-communications.md) | TC-M16-002 | Simulate sending then delivery | AC-M16-002 | Sent and delivered appear separately with zero real calls |
| [M16](modules/M16-communications.md) | TC-M16-003 | Run a failed attempt followed by a retry | AC-M16-003 | Both attempts are retained |
| [M16](modules/M16-communications.md) | TC-M16-004 | Acknowledge a delivered message twice | AC-M16-004 | One logical acknowledgement is visible |
| [M16](modules/M16-communications.md) | TC-M16-005 | Exhaust the proposed retry policy | AC-M16-005 | Failure remains visible without a false success |
| [M16](modules/M16-communications.md) | TC-M16-006 | Walk the success path and a failure branch | AC-M16-006 | Queued, sent, delivered, acknowledged and failed each have distinct labels |
| [M16](modules/M16-communications.md) | TC-M16-007 | Replay one committed M00 outbox event | AC-M16-007 | One logical message exists and no external channel was used |
| [M17](modules/M17-integration-adapters.md) | TC-M17-001 | Run the same contract check on mock implementations | AC-M17-001 | Each exposes the approved interface |
| [M17](modules/M17-integration-adapters.md) | TC-M17-002 | Run mocks without credentials | AC-M17-002 | All synthetic calls finish without real network access |
| [M17](modules/M17-integration-adapters.md) | TC-M17-003 | Pass a malformed synthetic payload | AC-M17-003 | Validation fails before invocation |
| [M17](modules/M17-integration-adapters.md) | TC-M17-004 | Attempt to activate a real adapter | AC-M17-004 | Activation is refused and mock mode remains isolated |
| [M17](modules/M17-integration-adapters.md) | TC-M17-005 | Inspect a synthetic attempt | AC-M17-005 | An attempt references its mock context without secrets |
| [M17](modules/M17-integration-adapters.md) | TC-M17-006 | Force a timeout and a deterministic failure | AC-M17-006 | Each returns the corresponding controlled failure |
| [M17](modules/M17-integration-adapters.md) | TC-M17-007 | Read health after mock recovery | AC-M17-007 | Health identifies the mock and never claims official verification |
| [M18](modules/M18-analytics.md) | TC-M18-001 | Aggregate two scoped incidents then an empty dataset | AC-M18-001 | Count matches two then zero with no fabricated data |
| [M18](modules/M18-analytics.md) | TC-M18-002 | Compare fixture start and end times | AC-M18-002 | Computed durations match the known intervals |
| [M18](modules/M18-analytics.md) | TC-M18-003 | Aggregate a linked and reversed pair | AC-M18-003 | Results match the approved fixture definitions |
| [M18](modules/M18-analytics.md) | TC-M18-004 | Count one failed communication among successful ones | AC-M18-004 | The failure count equals one |
| [M18](modules/M18-analytics.md) | TC-M18-005 | Review a simulated coordination metric | AC-M18-005 | Its label explicitly limits it to synthetic performance |
| [M18](modules/M18-analytics.md) | TC-M18-006 | Open analytics with mixed organization fixtures | AC-M18-006 | Only authorized aggregates appear without personal details or victim locations |
| [M18](modules/M18-analytics.md) | TC-M18-007 | Inspect each metric’s explanatory view | AC-M18-007 | Definition and limitations are available for every displayed metric |
| [M19](modules/M19-workflow-simulator.md) | TC-M19-001 | Run the same approved synthetic scenario twice | AC-M19-001 | The expected checkpoints agree across runs |
| [M19](modules/M19-workflow-simulator.md) | TC-M19-002 | Start with unsafe isolation configuration | AC-M19-002 | Execution stops before any outbound action |
| [M19](modules/M19-workflow-simulator.md) | TC-M19-003 | Replay a duplicate-report scenario | AC-M19-003 | The result records observed and expected report counts separately |
| [M19](modules/M19-workflow-simulator.md) | TC-M19-004 | Interrupt and restore the fixture connection | AC-M19-004 | The run captures queued and resumed states |
| [M19](modules/M19-workflow-simulator.md) | TC-M19-005 | Race two simulated reservations | AC-M19-005 | The observed conflict outcome is recorded against the expected one |
| [M19](modules/M19-workflow-simulator.md) | TC-M19-006 | Advance the simulation clock beyond the readiness policy | AC-M19-006 | The result records whether stale information was labeled |
| [M19](modules/M19-workflow-simulator.md) | TC-M19-007 | Inject a simulated communication failure | AC-M19-007 | Failure is observable and zero real contacts occur |
| [M19](modules/M19-workflow-simulator.md) | TC-M19-008 | Store results for two isolated runs | AC-M19-008 | Each result belongs to its own run |
| [M19](modules/M19-workflow-simulator.md) | TC-M19-009 | Supply a deliberately mismatched expectation | AC-M19-009 | The comparison exposes both values and flags the difference |
| [M19](modules/M19-workflow-simulator.md) | TC-M19-010 | Reset the isolated scenario and rerun | AC-M19-010 | The fixture reproduces the outcome and the non-simulation sentinel remains unchanged |

## Step 2.4.3 — database proposal

See [database suites](database/DATABASE_TEST_SPECIFICATIONS.md) for parameterized constraint checks and scenario tests. No runtime execution or migration has occurred.

## Steps 2.4.4–2.4.6

[Consolidated inventory and targets](testing/INVENTORY.md) and [synthetic scenarios](testing/SCENARIOS.md). All 326 existing and proposed module, database, REST and security cases are **NOT EXECUTED**.

### M01 authorization amendment

- TC-M01-003 verifies that an explicitly granted administrator becomes the
  initial administrator and that membership failure rolls back organization creation.
- TC-M01-004 checks attributable grant issuance and denial of self-assignment,
  creation by organization administrators and access outside active memberships.
- TC-M01-005 checks shared-account denial and concurrent administrator changes.
  A write that would leave the organization without an active administrator fails.

M03 proof coverage includes expiry, revocation, cross-report proof denial, locked
rotation and API-018 replay conflicts. Compare original evidence and receipt
expiry before and after correction. Verify the receipt credential is absent
from response bodies, captured logs and audit metadata.
