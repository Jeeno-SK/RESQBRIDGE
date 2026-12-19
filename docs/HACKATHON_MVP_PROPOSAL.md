# Hackathon MVP scope proposal

**Status: Owner approved.** This release profile preserves the [20-module baseline](ARCHITECTURE_BASELINE.md), module IDs, ownership and mandatory cases.

## Dependency and contract review

At `4bcbc88`, M00–M02 are implemented and accepted. The remaining six proposed modules have specifications and contracts, with no corresponding application packages in the current tree. Use the [development record](DEVELOPMENT_STATUS.md) and M00–M02 acceptance reports for evidence. Historical draft and test labels in baseline documents do not override the owner approvals or recorded results.

| Module | Direct implementation prerequisites | Additional database/runtime considerations |
|---|---|---|
| M03 | M00, M02 | M01 owns account and organization FKs. M03 owns receipt proof and submission deduplication even without M05. |
| M04 | M03 | Uses M01 and M03 records. Reuse M00 PostGIS and preserve source and uncertainty. |
| M07 | M03, M04 | Uses M01 scope. M07 anchors the UIR, with originals and resolutions remaining under their owners. |
| M12 | M01, M02, M07 | Must pass its review workflow without M13, M14 or M16. Optional panels read downstream data through owner selectors. |
| M16 | M01, M02, M07 | M00 outbox and consumer receipts are also database/runtime dependencies. The current event catalog creates a separate M15 integration issue. |
| M13 | M12 | Uses M01 scope. Reservation, responder acceptance and state history work independently of M16 transport. |

The proposed set contains every direct and transitive registry prerequisite and every direct FK parent. The [migration phase plan](database/MIGRATION_PLAN.md) also describes numbered phase barriers. The owner permits skipping deferred phases only after dependency closure, migration integrity and future upgrade compatibility are verified.

### Decisions required before dependent work

1. **M16 partial deployment.** The owner approved [release-profile-aware consumption](modules/M16-communications.md#release-profile-consumption). M15 remains mandatory in the full profile and is explicitly deferred in the MVP. Preserve delivery history and require actual receipts from each enabled mandatory consumer. Treat missing enabled handlers as a failure. M16 acceptance must verify both profiles, replay, and migration compatibility before it can be demonstrated as complete.
2. **Actor discovery and navigation.** The [operations inventory](api/OPERATIONS.md) exposes intended-recipient acknowledgement and assignment update by ID, while the current UI provides identity and audit history only. Review how dispatchers reach incoming reports and responders reach their own message and assignment IDs. For the hackathon, prefer safe references shared in the isolated fixture or from the authorized command results, deep-linked into a scoped screen. Exercise foreign-ID denial. If existing contracts cannot support usable scoped access, propose the smallest read-only owner projection through change control. Do not use privileged database access as a user workflow or treat an ID as authorization.
3. **M02 integration.** Reuse the current transactional audit interface. The current [recorder](../backend/apps/security_audit/services.py) enumerates M01 business actions. Add only the new milestone's approved audit vocabulary and ownership checks with corresponding tests. Preserve rollback on mandatory audit failure, safe denial logging, and request-ID correlation.

## Implementation order and essential features

Reuse the accepted M00–M02 stack. Proposed build order is **M03 → M04 → M07 → M12 → M16 → M13**, preserving the relative order of included modules. The accepted M12 flow is the fallback if M16 acceptance is unfinished. The owner approved the relative order shown above.

| Milestone | Minimum usable experience and required behavior |
|---|---|
| [M03](modules/M03-witness-reporting.md) | One keyboard-friendly English/Tamil witness form with values retained on language change. Validate description, estimate and uncertainty. Record attributed hazard wording without M08 review. Use a client UUID, configured synthetic intake organization, HTTPS receipt proof, replay checks, access and rotation, append-only corrections, and one safe synthetic attachment path. Attachments are optional for witnesses but remain in module acceptance. |
| [M04](modules/M04-location-resolution.md) | One reviewer panel for validated observation, manual point or incomplete location, provenance and uncertainty. Keep normalized and reviewed values distinguishable from originals. Use the existing spatial stack and simple controls. Defer third-party map, geocoder and routing integrations. |
| [M07](modules/M07-incident-reconciliation.md) | One incident view with deterministic candidate generation, human link and unlink, original evidence, and attributable lifecycle and history. Reuse owner selectors and retain explicit review and closure guards. A missing optional module must not be interpreted as proof that deployed assignments are closed. |
| [M12](modules/M12-dispatch-center.md) | One scoped queue with search/filter, incident timeline, provenance and a reviewed decision with rationale. Review and decision must work without downstream modules. Show reported, verified and simulated facts distinctly. Add optional read-only panels as their owners become available. |
| [M16](modules/M16-communications.md) | One mock-only message template and delivery history with queued, sent, delivered, acknowledged and failed states. Use capped retries, idempotent effects, exact recipient acknowledgement and visible failures. Do not add providers or live channels. |
| [M13](modules/M13-resource-coordination.md) | One simulated resource type with availability, history and a reservation tied to a reviewed M12 decision. Exercise authorized responder acceptance, valid lifecycle completion and release, and concurrency protection. Delivery and assignment acceptance remain separate facts. |

Reuse the existing React shell, localizations, generated API types, session and CSRF handling, and structured error UX. Use a single incident workspace with focused witness and responder screens. Keep fixture tooling outside product roles. Use approved operation ranges [API-015–022, API-027–034, API-054–063 and API-075–078](api/OPERATIONS.md). Add no dependency or contract change just for demo polish.

## Acceptance gates

Keep all mapped mandatory module, API, PostgreSQL and security cases. The MVP smoke workflow is additional evidence, and narrowing its story does not remove existing obligations. See the [test plan](TEST_PLAN.md), [traceability](TRACEABILITY_MATRIX.md), and [synthetic scenarios](testing/SCENARIOS.md). Exercise the applicable scenario assertions against the selected profile. QA-03 includes hospital and handover assertions, and QA-01 and QA-04 include offline assertions. Their excluded legs must be identified as deferred full-system coverage, not reported as passed.

| Gate | Evidence for the MVP |
|---|---|
| Intake and privacy | TC-M03-001–010. Concurrent unchanged replay yields one original. Changed replay conflicts. Missing, rotated or invalid proof cannot expose a receipt. Exercise file validation and scoped storage, immutable addenda, and no proof, private coordinates or raw payload leakage. |
| Location and provenance | TC-M04-001–007 and TC-M07-001–008. Invalid coordinates fail. Unknown points stay unknown. Two reports can link to one UIR and one can be unlinked without changing originals or erasing attribution. |
| Decisions and authorization | TC-M12-001–008. Review works with downstream modules absent. Search and direct object requests disclose nothing across organizations. Decisions retain rationale and audit history. Exercise expired, inactive and wrong-role sessions. |
| Simulation and contention | TC-M16-001–007 and TC-M13-001–007. Replay creates one effect, failed and retried attempts remain visible, acknowledgement is exactly scoped, and only one concurrent reservation wins. Real egress stays disabled. |
| Release | PostgreSQL clean install and upgrade from accepted M02, applicable DB/API/permission negative tests, audited rollback, M00–M02 regressions, tests in both supported browsers, keyboard and bilingual intake, and two reproducible live runs in an isolated synthetic environment. |

## Demonstration workflow

1. Start an isolated demo environment with separate synthetic database credentials, mock-only delivery and a visible **Simulation only** label. Seed an intake organization, an unrelated organization, scoped witness/dispatcher/responder/auditor identities as needed, and an available simulated resource. Keep real notifications disabled.
2. Submit two live synthetic witness reports for one incident. Switch language on a populated form and submit one report with uncertain location. Show the server receipt as confirmation of storage only.
3. Review a manual location observation, show its provenance and uncertainty, and link the reports after the candidate appears. Show the immutable originals and review timeline.
4. Record a dispatcher decision with rationale. After M13 is available, reserve the simulated resource from that decision. In the full MVP, separately queue a mock message, show a recoverable failure and retry, and acknowledge the message as the intended responder. Accept and progress the assignment separately and show the audit trail.
5. Demonstrate denial with an unrelated organization or role, then return to the scoped timeline. Keep a reproducible restore or reset of the disposable demo fixture. If M16 or M13 has not passed, end at the latest accepted milestone and omit its controls.

**Implemented now:** M00 infrastructure and isolation, M01 identity and scope, and M02 audit and request protection. **To build for the MVP:** live witness intake, location review, reconciliation and dispatcher review, with simulated coordination facts in M16 and M13. **Deferred:** M05, M06, M08, M09, M10, M11, M14, M15, M17, M18 and M19. A scripted demo uses M00 isolation and synthetic fixtures, leaving the M19 scenario engine deferred. Witness hazards and estimates remain raw evidence with no M08/M09 interpretation. Hospital views, real communications, external integrations, AI and offline queues are outside the demonstrated profile.
