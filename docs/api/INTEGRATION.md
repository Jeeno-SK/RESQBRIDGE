# Internal integration and frontend contract

**DRAFT — PENDING ARCHITECTURE APPROVAL**

Internal selectors take scoped actor context and a typed key or bounded filter, then return a sanitized projection or scoped absence. Commands take scoped context, validated input, correlation ID and applicable operation ID and expected version. They return committed references and the new version or a typed error. Owner services check authority within the transaction. No importing optional consumers. M05 local interfaces accept the client UUID and an authorized queue context.

| Owner | Interface | Mode |
|---|---|---|
| M00 | validate_environment | Query or validation |
| M00 | append_outbox | Command |
| M00 | read_health | Query or validation |
| M01 | authenticate_session | Command |
| M01 | check_access | Query or validation |
| M01 | change_membership | Command |
| M02 | record_security_event | Command |
| M02 | record_audit | Command |
| M02 | select_history | Query or validation |
| M03 | submit_report | Command |
| M03 | append_addendum | Command |
| M03 | select_receipt | Query or validation |
| M04 | normalize_observation | Command |
| M04 | resolve_location | Command |
| M04 | select_resolution | Query or validation |
| M05 | enqueue_local | Command |
| M05 | resume_submission | Command |
| M05 | check_idempotency | Query or validation |
| M06 | start_job | Command |
| M06 | select_source | Query or validation |
| M06 | review_suggestion | Command |
| M07 | find_candidates | Query or validation |
| M07 | link_report | Command |
| M07 | unlink_report | Command |
| M07 | select_incident | Query or validation |
| M08 | record_hazard | Command |
| M08 | review_hazard | Command |
| M08 | select_hazards | Query or validation |
| M09 | register_victim | Command |
| M09 | append_observation | Command |
| M09 | select_history | Query or validation |
| M10 | publish_version | Command |
| M10 | select_approved | Query or validation |
| M10 | check_cache_eligibility | Query or validation |
| M11 | verify_profile | Command |
| M11 | check_eligibility | Query or validation |
| M11 | assign_task | Command |
| M11 | cancel_task | Command |
| M12 | select_queue | Query or validation |
| M12 | select_timeline | Query or validation |
| M12 | record_decision | Command |
| M13 | reserve_resource | Command |
| M13 | acknowledge_assignment | Command |
| M13 | release_resource | Command |
| M14 | record_snapshot | Command |
| M14 | select_readiness | Query or validation |
| M14 | select_history | Query or validation |
| M15 | prepare_handover | Command |
| M15 | amend_version | Command |
| M15 | record_acknowledgement | Command |
| M16 | queue_message | Command |
| M16 | process_attempt | Command |
| M16 | acknowledge_message | Command |
| M17 | validate_mock_input | Query or validation |
| M17 | invoke_mock | Command |
| M17 | select_health | Query or validation |
| M18 | select_metrics | Query or validation |
| M18 | calculate_durations | Query or validation |
| M18 | describe_metric | Query or validation |
| M19 | validate_scenario | Query or validation |
| M19 | execute_run | Command |
| M19 | compare_results | Command |
| M19 | reset_run | Command |

[Event catalog](../../contracts/events/event-catalog.json) records v1 events. Use UUID keys and UTC instants. Commit owner data and minimal outbox envelope atomically, claim with leases and retry bounded failures. Commit the consumer effect and the proposed E47 receipt together. Quarantine unsupported versions. Resolve sensitive data only through an authorized selector. M15 may consume M16 delivery outcomes without a return dependency. Other subscribers require explicitly approved registration. Real delivery adapters stay disabled. AI hooks fail open for reporting and closed for authoritative mutation.

Generate TypeScript types from the reviewed OpenAPI in M00 and fail contract drift checks. Use same-origin credentials and obtain CSRF before writes. Partition query keys by identity, organization, locale and filters. Clear private caches on logout or scope change. Keep private HTTP responses no-store and prevent service-worker caching. Page with opaque scope-bound cursor ordered by creation time and UUID, default 25 and maximum 100. Use ETag and If-Match for guarded modifications. On 412 reload and review before resubmission. On 401 pause queue and reauthorize. Honor Retry-After, encoded retryability and unchanged operation identity. Never auto-repeat non-idempotent writes. Render localized safe errors and retain only correlation IDs in diagnostics.

M03 deduplicates organization plus client UUID before M05 exists. M05 rechecks authorization on synchronization, and conflicting canonical content returns 409. The anonymous client generates 32 random bytes using a cryptographically secure generator before submission and retains the proof for the retry window in client memory or approved protected storage outside IndexedDB. Send it only over HTTPS in X-Receipt-Proof. The server assigns the configured synthetic intake organization and stores only a scoped keyed SHA-256 verifier. Never echo proof or expose it in URLs, telemetry or logs. Retry with the same UUID, canonical payload and original proof. With valid unrevoked proof, return the existing receipt after a lost response. Changed content conflicts. Missing or invalid proof reveals no report state. Rotation requires valid existing proof and a new independently generated client proof in X-New-Receipt-Proof. Serialize rotation and reject reuse. If both proof and response are lost, fail closed. Separate anonymous recovery is excluded.

Hospital-side reads require active coordinator membership, same organization, exact facility grant and authorized recipient scope. Return only recipient-scoped handover data. Acknowledgement also requires current handover version, intended delivered recipient and an eligible simulated delivery. Deny without effects if any predicate fails.

The event catalog assigns each versioned event an owning aggregate, typed minimal payload, scope rule and authorized consumers. Empty consumer lists mean no authorized subscriber. The producer validates aggregate ID against the payload reference. Consumers recheck organization and correlate by inherited UUID. An operator may replay under the original event identity with an audit reason. Preserve completed receipts. Retries provide at-least-once delivery with idempotent effects.

M14 allows an active authorized organization administrator to provision a synthetic hospital in the server-resolved organization without a pre-existing facility grant. API-089 issues and API-090 revokes audited grants. Issue requires an active coordinator membership in the same organization and rejects a duplicate active pair. Revoke checks that the grant belongs to the path hospital and returns existing revocation without another mutation on authorized replay.

[Synthetic report example](../../contracts/examples/report.json) is the JSON body only. Anonymous submission also requires X-Receipt-Proof and CSRF. Generate fresh synthetic proof in tests. Never commit reusable credential material.

M01 sends synchronous business evidence through `common.audit.record_audit`;
the registered M02 owner implementation persists it on the same transaction.
Stable evidence IDs deduplicate replays without changing history. Persistence
failure aborts the owner mutation. Existing M01 outbox events stay independent.

D04 permits append-only API-018 correction under an active bound receipt or
authenticated report ownership. Recheck scope and proof before accepting a
replay, compare the operation ID and canonical text, and record at most one
addendum, redacted audit row and corresponding outbox event.
