# Development status

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## Historical documentation preparation

The proposed baseline covers M00–M19. All five ADRs await approval. No module implementation, dependency lock, database migration, generated contract or application test result is recorded. M00 has not started.

Step 2.4.2 prepared 20 draft specifications and 153 proposed requirement / acceptance / test mappings. The proposed single-owner inventory and operations await approval. No runtime verification has occurred.

## Unresolved decision register

| ID | Area | Decision needed |
|---|---|---|
| D01 | Modules | Specify exclusions and service interfaces, including M09 victim management and M15 handover. Identify M19 scenario prerequisites. |
| D02 | Safety | Define workflow transitions, bilingual status wording, human review authority and approved M10 content. |
| D03 | Isolation | Define separate configuration and storage, safe failure behavior and verification before M16 or M17 can communicate. |
| D04 | Security | Define actors, organization assignment, permissions, anonymous receipt protection, session expiry, audit scope and retention. |
| D05 | Data | Assign each entity one owner. Specify UIR representation, fields, relationships, constraints and reversible link history. |
| D06 | Contracts | Assign operations, define payloads, errors, event delivery and consumer behavior, including duplicate processing. |
| D07 | Offline | Define expiry, retry limits, conflict resolution, UUID deduplication scope, reauthorization and local deletion. |
| D08 | AI | Specify approved providers, data exposure, reviewer responsibilities and fallback behavior. |
| D09 | Environment | Verify proposed versions and lock dependencies in M00. Define deployment, recovery and rollback. |
| D10 | Verification | Specify module acceptance criteria, non-functional targets, test mappings and research evidence. |
| D11 | Governance | Record ADR evaluations, approval authority and revision history. |

## Integration risks

The owner approved deferring D09 and the runtime verification portion of D10 to mandatory M00 acceptance gates. Their [measurable criteria](deployment/COMPATIBILITY.md) remain unexecuted. This deferral leaves architecture choices and non-runtime D10 decisions pending.

M08 precedes M06 and must work without it. M19 runs last in the proposed order, while isolation is required throughout. Offline retries may cross session expiry. Coordinate D04 and D07 before defining receipt access. M00 outbox delivery and M16 communication outcomes need distinct meanings under D06.

## Decision options awaiting approval

These entries extend the register above. Options and review roles are proposed. No approval is recorded.

| ID | Modules | Proposed options | Dependencies | Risk | Required approval |
|---|---|---|---|---|---|
| D01 | M00–M19 | Approve owner services and selectors, compare partial scenario prerequisites with the full M00–M18 set for M19 | Registry and scenario catalog | Hidden imports and cycles | Architecture |
| D02 | M03, M06–M16 | Review bilingual transitions and static content together or by workflow | D01 and content review | Misleading emergency status | Safety and product |
| D03 | M00, M11–M17, M19 | Evaluate separate stores versus separately provisioned simulation environments, both with fail-closed outbound restrictions | Deployment boundaries | Unintended contact or reset | Security and infrastructure |
| D04 | M01–M19 | Compare scoped receipt proof with session-bound access for eligible flows. Review actor rules and retention separately | Actor inventory and privacy review | Disclosure or lockout | Security and privacy |
| D05 | M00–M17, M19 | Review single-owner inventory and M07 identity. Compare immutable link history with versioned associations | D01 | Loss of provenance | Data architecture |
| D06 | M00–M19 | Evaluate owner commands versus idempotent event notification per operation | D01, D05 | Duplicate effects or false acknowledgement | API and domain owners |
| D07 | M03–M05, M10 | Compare manual resume and authorized retry after reauthentication. Specify expiry and local cleanup | D04, D05, D06 | Lost drafts or replay | Privacy and reporting |
| D08 | M03, M06, M08 | Keep disabled or use approved mocks pending provider review | D02, D04 | Unreviewed output | Safety and privacy |
| D09 | M00, M17, M19 | Evaluate isolated Compose builds and CI parity, recovery and rollback checks | D03 and stack verification | Environment drift | Infrastructure |
| D10 | M00–M19 | Review fixture-based checks per module alongside system scenarios | D01, D02, D06 | Unsupported success claims | Quality and domain reviewers |
| D11 | M00–M19 | Evaluate approval by ADR or by versioned baseline with recorded sign-off | Decision records | Ambiguous authority | Project governance |

## Proposed clarifications

- D01 and D05 — M07 anchors the UIR. Source records stay with their owners. M19 would require M00–M18 for full-system runs only.
- D05 and D07 — M03 protects original report uniqueness independently. M05 later owns retry records. Specify atomic duplicate handling across the two owners.
- D02 and D06 — distinguish M15 recipient acknowledgement from M16 message acknowledgement and M00 event persistence.
- D03 — require M00 isolation before communication-capable modules. M19 may reset only scoped simulation state.

## Step 2.4.3 — database proposal

Database documentation drafted for 45 original tables and two proposed additions. No migration, implementation or runtime testing. [SC-01 through SC-10](database/SCHEMA_CHANGE_REGISTER.md) extend D01–D11 without approving them. D05 now has a proposed inventory, history and fields. D07 has a replay proposal. M00 compatibility and D04/D08 security approval remain outstanding.

## Steps 2.4.4–2.4.6

Draft API, defensive security and quality/deployment artifacts prepared. Runtime tests **NOT EXECUTED**. D01–D11 remain open. See [security decisions](security/DECISIONS.md) and [proposed quality targets](testing/INVENTORY.md). Architecture audit and owner approval are separate gates.

## Owner-approved design directions

Synthetic emergency coordination only. Deny by default using role and object checks. Anonymous intake uses server-controlled organization assignment. Handover access is narrowly scoped within one organization. Receipt proof is generated by the client and stored only as a verifier. Separate simulation databases and credentials use mock-only adapters. AI is optional and human reviewed. M00 owns the shared outbox and isolation safeguards, M07 owns the UIR and M16 owns simulated communications. D09 and runtime D10 remain mandatory M00 gates. Final baseline approval, E46/E47 and remaining detailed decisions are separate.

## v1.0.0-architecture candidate

The [draft baseline](ARCHITECTURE_BASELINE.md) records owner decisions on facility eligibility, proof loss, E46 and E47. SC-11 facility-grant storage awaits explicit approval. The event catalog and operation-level acceptance assertions are synchronized. Final architecture approval remains pending. D09 and runtime D10 remain mandatory M00 gates.


## Final architecture approval

The owner approved [v1.0.0-architecture](ARCHITECTURE_BASELINE.md), including E46, E47 and E48. SC-11 passed documentation validation and is closed. Earlier draft entries above are historical. D09 and runtime D10 remain mandatory M00 gates. No implementation, runtime tests or Git execution occurred.

## Approved SC-12 corrections

Current status remains owner-approved v1.0.0-architecture. SC-12 resolves provisioning and exact grant administration, and separates recipient-scoped reads from acknowledgement. 48 entities, 90 REST operations and 326 test specifications. Step 4-B is pending. Runtime tests are NOT EXECUTED. D09 and runtime D10 remain M00 gates.

## Corrected baseline approval

The owner approved the SC-12 corrections and manifest. Step 4-B is pending. D09 and runtime D10 remain mandatory M00 acceptance gates.

## M00 complete

All ten M00 acceptance cases and the mandatory D09 and runtime D10 gates passed. The acceptance rerun verified structured validation errors and durable outbox visibility after commit. Hosted GitHub Actions passed on the clean tree, failed at Ruff for the isolated unused import, and passed again after removal. See the [acceptance report](deployment/M00_ACCEPTANCE.md) and [runbook](deployment/M00_RUNBOOK.md). M01 remains unstarted.


## M01 complete

The owner approved the [D04 M01 amendment](security/DECISIONS.md#d04-m01-amendment).
Local develop advanced to the fetched M00 baseline 6271ff0. The M01 branch starts
at that revision. The preserved M00 integration branch has the same tree.
The owner approved the remaining provisioning and provenance decisions. See the
[M01 acceptance report](deployment/M01_ACCEPTANCE.md) for implementation evidence.

M01 models, migrations, operator workflows, HTTP endpoints and browser
integration are implemented on `m01/identity-access`. PostgreSQL, browser and M00 runtime acceptance passed. Hosted backend and frontend CI passed on the implementation.
Integration and its checks are tracked in [PR #2](https://github.com/Jeeno-SK/RESQBRIDGE/pull/2).

## M02 COMPLETE

The M02 feature branch starts at develop commit `da91a0d`. M00 and M01
acceptance records are present, M01 post-merge CI passed on that commit, and
Docker Desktop reported engine 29.8.1. The approved architecture baseline
governs the M02 module, API-013/API-014 and E05/E06 despite historical draft
labels.

The owner approved the D04 M02 amendment and shared counter support. All M02
local acceptance and M00/M01 regressions passed. [PR #3](https://github.com/Jeeno-SK/RESQBRIDGE/pull/3)
integrated M02 at `4f114d0`. Backend and frontend checks passed on the
[merge commit](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/50023701763).
See the [acceptance report](deployment/M02_ACCEPTANCE.md).


## M03 local acceptance passed

The owner approved the nine-module MVP profile and M16 consumer rules.
The M03 feature branch starts from accepted M02 develop revision `4bcbc88`.
GitHub's post-merge CI passed and Docker Engine 29.8.1 is available.

The owner approved D04 receipt authorization and expiry and amended API-019
to require declared PNG or JPEG with a decoded pixel limit. Intake, protected
receipt access and rotation, corrections and private attachments passed local
acceptance. The [M03 acceptance report](deployment/M03_ACCEPTANCE.md) records
PostgreSQL clean and upgrade runs, repeated HTTPS browser verification and the
M00–M02 regressions. Hosted verification and integration are tracked with the
M03 pull request.

## M04 local acceptance passed

M04 starts from `develop` at accepted M03 merge `743d8bd`. The approved
API-021/022 location projection and API-020/022 accuracy limits are implemented.
The [acceptance record](deployment/M04_ACCEPTANCE.md) records PostGIS clean
and upgrade checks, repeated HTTPS browser runs, and the M00–M03 regressions.
Hosted verification and integration are tracked on the M04 pull request.

## M07 local acceptance passed

M07 starts from accepted M04 merge `8b0e1ff`. The UIR, deterministic
suggestions, dispatcher reconciliation, reversible associations and
protected history are implemented. The [acceptance record](deployment/M07_ACCEPTANCE.md)
covers PostGIS clean and upgrade checks, repeated HTTPS verification and
M00–M04 regressions. Closure requires the authorized M13 assignment check.
Hosted verification and integration are tracked on the M07 pull request.

## M12 dispatcher command center

M12 starts from the M07 merge at `7a38167`. The approved M12 contract update
makes API-054 an incident queue, reuses scoped M07 projections in API-055 and
API-056, and makes new API-057 decisions conditional on the current incident
ETag. M12 owns append-only decision records and emits
`DispatchDecisionRecorded` in the same transaction as the audit evidence.
See the [M12 verification record and demo](deployment/M12_ACCEPTANCE.md).
The owner verified the live demonstration and approved M12 for acceptance
and integration. [PR #8](https://github.com/Jeeno-SK/RESQBRIDGE/pull/8)
records the merge revision and hosted checks.

## M16 simulated communications

M16 starts from the accepted M12 merge at `cc74afc`. It records synthetic
delivery attempts and recipient acknowledgements using scoped M12
decisions and durable M00 events. API-075 and API-076 reflect the owner-approved
changes described in the [M16 verification record](deployment/M16_ACCEPTANCE.md).
The owner accepted M16 for the nine-module MVP. [PR #9](https://github.com/Jeeno-SK/RESQBRIDGE/pull/9) merged into
`develop` at `eb04f93e7dd789520e2856afc514729424769b8a`. [Post-merge CI](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/50329023929) records backend and frontend verification.

## M13 synthetic resource coordination

M13 starts from accepted develop revision `8df8456`. It uses scoped reviewed
M12 decisions, exact responder membership and M00/M02 transactional events
and audit. The [M13 verification record](deployment/M13_ACCEPTANCE.md)
documents the approved read projections, closure check and demo.
The owner accepted M13 for the nine-module MVP. [PR #11](https://github.com/Jeeno-SK/RESQBRIDGE/pull/11) merged into
`develop` at `393e57130ffb17c2d4f787d1b57027c2d85480f1`. [Post-merge CI](https://github.com/Jeeno-SK/RESQBRIDGE/actions/runs/50366935855) records backend and frontend verification.

## First stable MVP release v0.1.0

The release contains the accepted M00–M04, M07, M12, M16 and M13 modules.
The pinned builds, 76 backend tests, seven frontend tests, Ruff, ESLint,
TypeScript, and the migration drift check passed. The M00-only PostGIS
fixture passed after its cleanup was made independent of downstream tables.
Separate PostGIS projects passed clean and upgrade verification for M01,
M02, M03, M04, M07, M12, M16 and M13, including the applicable concurrency
and database privilege checks.
Chromium 160.0.8195.19 and Firefox 162.0 passed the local smoke and signed-in
workflows, including HTTPS attachments, evidence review, simulated delivery,
exact-responder assignment, resource release and incident closure.
The four-environment isolation, dependency recovery, snapshot restore and
release rollback checks passed with unchanged environment sentinels.

The dependency audit led to removal of unused Django REST Framework and
updates to the existing Vitest and pytest test runners. The updated npm
lockfile preserves frontend production dependencies. The updated Python
and npm audits reported no known vulnerabilities in the resolved packages.
See the [release notes](../CHANGELOG.md) and [startup and demo instructions](../README.md).

## M05 offline synchronization development release

M05 starts from accepted `develop` at `93189c7`. The owner approved SC-03,
the D04/D05/D07 offline policy, the optional API-015 replay principal header,
and Dexie 4.2.1. The `m05` profile adds scoped IndexedDB drafts and queued
report replay, the M05 ledger migration, and an HTTPS public shell. M03
retains intake, receipts, audit and report deduplication. The stable MVP
profile and its event obligations are preserved.

See the [M05 acceptance record](deployment/M05_ACCEPTANCE.md) for verification
and the [README](../README.md#m05-offline-development-demo) for the demo.
The owner accepted M05 for inclusion in Stage 3.

## M08 scene hazard intelligence development release

M08 starts from accepted `develop` at `93189c7`. The owner approved the
`m08` release profile and an additive API-035/036/037 reference projection
with the API-036 incident filter. M08 owns attributed hazard observations,
human review and append-only corrections. M03 retains raw witness evidence
and M07 retains incident and report-link ownership. Mock communications
retain the accepted MVP obligations. Optional M06 integration is deferred.

See the [M08 acceptance record](deployment/M08_ACCEPTANCE.md) and the
[HTTPS demo instructions](../README.md#m08-scene-hazard-development-demo).
The owner accepted M08 for inclusion in Stage 3.

## M09 multi-victim management development release

M09 starts from accepted `develop` at `93189c7`. The owner approved `m09`,
the API-092 list and compatible reference amendments, and exact M13
assignment scope for responders. M09 records synthetic aliases and
append-only non-diagnostic observations per incident and victim. Its
read-only preparation view combines victim details and history.

See [acceptance evidence](deployment/M09_ACCEPTANCE.md) and the
[HTTPS demo](../README.md#m09-multi-victim-development-demo). The owner accepted M09 for inclusion in Stage 3.

## M10 first-response guidance development release

M10 starts from accepted `develop` at `93189c7`. The owner approved the
`m10` profile, tenant-owned articles, a configured synthetic publisher,
API-093 and the additive reference and approval projections. The reader
shows only published translations online. The fixed bilingual notices are
available offline. Demo content is synthetic. See the
[M10 acceptance record](deployment/M10_ACCEPTANCE.md). The owner accepted M10 for inclusion in Stage 3.

## Nine-module MVP interface redesign

The redesign uses the existing readiness, session, audit and dispatcher
permissions. It keeps witness drafts in memory when switching views.
Authorized report and reviewed-location selections can be passed between
the dispatcher, location review and incident review screens without
re-entering their IDs. Membership choices appear only when the existing
administration response exposes them for the current organization.
Recipient-only messages and assignments require an exact reference and
server authorization. The UI uses the approved API, schema and dependency locks.

The pinned frontend production build, ESLint, seven frontend tests, 76
backend regression tests, Ruff and migration drift checks passed. The Windows
Compose regression exposed a CRLF checkout of the PostgreSQL initializer.
The repository now preserves LF for that script and the fresh Compose
projects verified startup through M13.

Chromium 160.0.8195.19 and Firefox 162.0 passed the nine-module browser
suite. The tests covered readiness, keyboard focus, English/Tamil draft
retention, scoped identity and audit, HTTPS receipts and attachments,
location and incident handoffs, dispatch decisions, mock delivery and
resource assignment through incident closure. Landing and dispatcher
layouts passed horizontal-overflow checks at 360, 768 and 1440 pixels.
The responder browser also verified dispatcher access denial.

## Stage 3 integration

The owner approved integration of M05, M08, M09, M10 and the MVP workspace
redesign. The cumulative release runs on the dedicated Stage 3 branch based
on accepted develop. Integrated acceptance and the final owner merge decision
are tracked in the [Stage 3 acceptance record](deployment/STAGE3_ACCEPTANCE.md).
