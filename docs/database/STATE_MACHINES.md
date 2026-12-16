# Lifecycle and transition policy

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

Only the listed owner service may transition a row. Check active scoped authority, lock the aggregate and compare version on mutable rows. Reject stale commands or unlisted edges without effects. Append redacted actor, time, prior and next state in the same transaction via M02 once available. Earlier modules use M00 event history until M02 integration. M07 and M13 also retain domain histories. Recorded means the fact is inserted once, with no status column. Permitted mutable metadata does not replace history. Terminal nodes have no outgoing edge. A dash under terminal indicates a renewable lifecycle.

## Derived and non-enum lifecycles

- Users begin inactive by service policy. M01 activates or deactivates after administrative review, invalidates sessions and denies further protected access until reactivated. Membership and organization must both be active. Membership role changes require reauthorization.
- M03 receipt starts valid, becomes irreversibly revoked or expires at its cutoff. Rotate by revoking then issuing a new row. Addenda and originals never transition. M07 links start active, close once by reviewed unlink and require a new row to relink.
- M14 derives unknown for missing snapshot or count, stale when the newest known observation exceeds the approved window, otherwise current. Use server UTC and reject future observations. A new snapshot alone refreshes evidence. Unknown never means capacity.
- Availability requires an available resource with no reserved, accepted or active assignment. Releasing the reservation follows its terminal transition. M11 availability also requires unexpired approved adult eligibility. Recheck expiry even before a scheduled update.
- Internal event completion, local persistence, server receipt, simulated message delivery, human acknowledgement and simulated assignment are separate facts. No state indicates real dispatch. See [client states](OFFLINE_STORAGE.md).


| Entity | Authority | Initial | Allowed changes | Terminal | Gate |
|---|---|---|---|---|---|
| outbox_events | M00 | pending | pending → leased, leased → done or retry or failed, retry → leased, failed → retry | done | Lease only due work. Reclaim expired leases and require operator review for failed replay |
| users | M01 | recorded | — | recorded | Activation requires M01 approval |
| organizations | M01 | active | active → inactive, inactive → active | — | Only administrators may reactivate |
| memberships | M01 | pending | pending → active or revoked, active → suspended or revoked, suspended → active or revoked | revoked | Require active organization and account |
| audit_events | M02 | recorded | — | recorded | authorized creation |
| security_events | M02 | recorded | — | recorded | authorized creation |
| reports | M03 | recorded | — | recorded | authorized creation |
| report_addenda | M03 | recorded | — | recorded | authorized creation |
| attachments | M03 | recorded | — | recorded | authorized creation |
| location_observations | M04 | recorded | — | recorded | authorized creation |
| location_resolutions | M04 | recorded | — | recorded | authorized creation |
| idempotency_records | M05 | processing | processing → complete or failed, failed → processing | complete | Recheck identity and fingerprint on retry |
| ai_jobs | M06 | queued | queued → running or disabled, running → succeeded or failed | disabled, succeeded, failed | Mock or disabled unless approved |
| ai_suggestions | M06 | pending | pending → accepted or rejected | accepted, rejected | Require successful source job and human decision |
| incidents | M07 | new | new → under_review or cancelled, under_review → verified or dismissed or cancelled, verified → coordinating or resolved or cancelled, coordinating → resolved or cancelled, resolved → closed | cancelled, dismissed, closed | Require human review, linked evidence for verification and no open assignments for closure |
| incident_reports | M07 | recorded | — | recorded | Close once under review |
| match_candidates | M07 | pending | pending → accepted or rejected | accepted, rejected | Require reviewer and explicit link command on acceptance |
| incident_events | M07 | recorded | — | recorded | authorized creation |
| hazard_observations | M08 | reported | reported → reviewed or disputed | reviewed, disputed | Human review only. Corrections append a successor |
| victims | M09 | recorded | — | recorded | authorized creation |
| victim_observations | M09 | recorded | — | recorded | authorized creation |
| guidance_articles | M10 | recorded | — | recorded | authorized creation |
| guidance_versions | M10 | draft | draft → approved or rejected, approved → published, published → withdrawn | rejected, withdrawn | Only approved translation and version may publish |
| volunteer_profiles | M11 | pending | pending → approved or rejected, approved → suspended or expired, suspended → pending or expired, expired → pending, rejected → pending | — | Check adulthood and qualifications before approval |
| qualifications | M11 | recorded | — | recorded | authorized creation |
| volunteer_tasks | M11 | assigned | assigned → acknowledged or cancelled, acknowledged → completed or cancelled | cancelled, completed | Require active eligible available adult before assignment and acknowledgement |
| dispatch_decisions | M12 | recorded | — | recorded | authorized creation |
| resources | M13 | available | available → offline, offline → available | — | Forbid taking a reserved resource offline without reviewed release |
| resource_status_events | M13 | recorded | — | recorded | authorized creation |
| assignments | M13 | proposed | proposed → reserved or cancelled, reserved → accepted or declined or cancelled, accepted → active or cancelled, active → completed or cancelled | cancelled, declined, completed | Reserve only available synthetic resources after reviewed decision |
| hospitals | M14 | recorded | — | recorded | authorized creation |
| hospital_capabilities | M14 | recorded | — | recorded | authorized creation |
| hospital_access_grants | M14 | active | active ? revoked | revoked | Reissue as a new row. Preserve issuer, revoker, timestamps and redacted audit. |
| readiness_snapshots | M14 | recorded | — | recorded | authorized creation |
| handovers | M15 | draft | draft → sent or cancelled, sent → acknowledged or amended or cancelled, acknowledged → amended, amended → sent or cancelled | cancelled | Validate common incident and intended hospital for each version |
| handover_versions | M15 | recorded | — | recorded | authorized creation |
| handover_acknowledgements | M15 | recorded | — | recorded | authorized creation |
| messages | M16 | queued | queued → sent or failed, sent → delivered or failed, delivered → acknowledged, failed → queued | acknowledged | Retry only when eligible. Require simulated delivery before human acknowledgement |
| delivery_attempts | M16 | recorded | — | recorded | authorized creation |
| message_acknowledgements | M16 | recorded | — | recorded | authorized creation |
| integration_configs | M17 | recorded | — | recorded | authorized creation |
| external_references | M17 | recorded | — | recorded | authorized creation |
| integration_attempts | M17 | recorded | — | recorded | authorized creation |
| simulation_runs | M19 | planned | planned → running or aborted, running → completed or aborted | aborted, completed | Validate simulation database and scenario prerequisites before starting |
| scenario_definitions | M19 | recorded | — | recorded | authorized creation |
| simulation_results | M19 | recorded | — | recorded | authorized creation |
| report_receipts | M03 | recorded | — | recorded | Revoke once before reissue |
| consumer_receipts | M00 | recorded | — | recorded | authorized creation |

## Service gates for supplementary flags

The recorded state in the table describes the row itself. For users, incident_reports and report_receipts the derived lifecycle above governs access even though the historical row remains recorded. An expired proof cannot become valid again. A closed association cannot be reopened. Reissue or relink creates a new row.

- M17 configuration begins disabled. Authorized operators may enable a validated mock or disable it. Invalid configuration disables use without falling back to a real service. No terminal enabled state.
- M10 cache permission starts false. Only a content reviewer can permit approved content. Withdrawal invalidates eligibility even if a device has not yet refreshed. Until cache validity rules are approved, keep caching disabled.
- M11 availability starts false and can change only under the current profile version. Suspended, expired or unavailable profiles cannot accept work. M11 qualification validity derives from verification and expiry instants.
- M00 failed events remain parked until authorized retry. M16 failed messages remain visible until approved requeue. Retry never erases a failed attempt. A failed M15 send leaves the draft or amended version unsent. When a message fails after simulated sending, show the joined delivery failure and block acknowledgement.
- Lock and compare versions even for these flags. Check the actor and previous value before writing. Record authorized changes through the same history procedure as state transitions. Do not treat an expired lease as another successful event.

M14 owns issuance and revocation. Require an authorized organization administrator, validate active coordinator membership and matching hospital organization, and commit the grant change and redacted M02 audit through owner services in one transaction. Serialize concurrent changes and allow one active hospital/membership pair. Revoke once without deleting history. Hospital-side operations check current membership, coordinator role, same organization and exact active grant, then deny when any condition fails.
