# Proposals awaiting approval

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

Confirmed inventory before this step — 45 named entities in 19 owning modules. No removals or renames. E46 and E47 are owner-approved additions. Final baseline approval remains pending. D01–D11 remain open in the [decision register](../DEVELOPMENT_STATUS.md). Exact runtime behavior awaits M00 and the owning phase. Security policy awaits Step 2.4.5.


| ID | Modules | Entities | FR anchors | Original | Proposal | Reason | Migration | Security | Integration | Approval |
|---|---|---|---|---|---|---|---|---|---|---|
| SC-01 | M00 | outbox_events consumer_receipts | FR-M00-008, FR-M00-008 | Shared relay only | Add E47 per-consumer ledger | Distinguish partial success | Create after event | Limit replay evidence | Idempotent consumers | Owner approved |
| SC-02 | M03 | reports report_receipts report_addenda | FR-M03-006, FR-M03-010, FR-M03-009 | Protected access unspecified | Add E46 verifier separate from original | Support revocation without overwrite | Create after reports before addenda | Protect proof and rotation | Recover lost response using retained proof | Owner approved |
| SC-03 | M03 M05 | reports idempotency_records | FR-M03-006, FR-M05-005 | Org, operation, pseudonymous principal and UUID | M03 uniqueness plus M05 scoped fingerprints | Additive after the accepted MVP | Apply report key first | Reauthorize after expiry | No M00 replay transfer | Owner approved for M05 |
| SC-04 | M03 M04 M07 M08 | reports location_observations location_resolutions incidents hazard_observations | FR-M03-006, FR-M04-002, FR-M04-006, FR-M07-001, FR-M08-001 | Location and hazard split open | Preserve raw intake and link reviewed point from M07 | Avoid reverse FKs | Add resolution reference in M07 | Restrict coordinates | Selectors retain evidence | Pending |
| SC-05 | M01 M02 | users organizations memberships audit_events security_events | FR-M01-001, FR-M01-003, FR-M01-004, FR-M02-002, FR-M02-001 | Identity policy open | Custom account and active scoped roles with restricted intake | Avoid privilege inheritance | Configure before first migration | No anonymous tenant selection | Session dependencies gated | Pending |
| SC-06 | M07 M12 M13 | incident_reports dispatch_decisions assignments | FR-M07-003, FR-M12-008, FR-M13-006 | Concurrency mechanism open | Conditional unique links and reservations | Prevent competing active rows | Validate existing conflicts first | Human attribution | Return conflict to caller | Pending |
| SC-07 | M14 M15 M16 | readiness_snapshots handover_versions handover_acknowledgements messages | FR-M14-004, FR-M15-005, FR-M15-006, FR-M16-001 | Freshness and version binding open | Derive freshness and acknowledge exact version | Avoid stale confirmation | Create M16 before M15 | Require intended recipient | Separate transport and handover | Pending |
| SC-08 | M00 M19 | simulation_runs scenario_definitions simulation_results | FR-M19-002, FR-M19-001, FR-M19-009 | Isolation topology unspecified | Use four separated database targets | Limit reset scope | Independent migrations | Separate privileges | M00 guard before M19 | Pending |
| SC-09 | M06 M08 | ai_jobs ai_suggestions hazard_observations | FR-M06-006, FR-M06-005, FR-M08-001 | AI integration optional | Keep reviewed suggestion provenance in M06 via source locator and M02 audit, no M08 FK | Preserve order | M06 follows M08 | Minimize source exposure | No automatic hazard write | Pending |
| SC-10 | M00–M19 | all | All 153 FRs | Entity names only | Propose catalog fields, keys, states, indexes, tenant checks and retention by owner | Provide a review baseline | Follow phase graph | D04 and D08 apply | D06 contracts pending | Pending |

## Open questions blocking implementation

1. D04 excludes cross-tenant referrals in this baseline.
2. D04 facility authorization is approved under SC-11 and SC-12.
3. D06 and D07 — response loss is recoverable with original client proof and unchanged UUID and payload. Proof loss fails closed. Separate anonymous recovery is excluded.
4. D03 and D09 — confirm the installed Django apps, custom user bootstrap, PostGIS privileges, independent workers and replica-free environment boundaries in M00. The six framework tables are a planning estimate.
5. D05 and D06 — approve the consumer receipt ledger and protected receipt table before generating migrations. Decide the audit retention horizon before referencing outbox rows from long-lived messages. Durable references prevent premature cleanup.

### E46 and E47 owner-approved rationale

- E46 report_receipts is required for the proposed independent revocation, rotation, expiry and history while reports remain immutable. A verifier on the report would need mutable credential state or another owner record.
- E47 consumer_receipts is required if a single shared relay tracks independently committed consumer effects. A single outbox completion flag loses that distinction. A single consumer or exclusively domain-specific idempotency could avoid the table, at the cost of changing the relay contract.

## SC-11 ? Closed

Owner approved E48 under M14. References M14 hospitals and M01 memberships and audit actors. Active-pair uniqueness, same-organization authority and one-time audited revocation enforce facility scope. DB-TC-073 specifies checks. Runtime verification remains pending.

## SC-12 ? Approved M14 administration and recipient scope

Owner approved organization-admin synthetic provisioning without a prior facility grant, audited M14 grant issuance/revocation (API-089/090) and distinct handover read and acknowledgement predicates. Existing E48 and module boundaries are unchanged. API-064 and API-070/073 retain identifiers. Hospital-side reads require active coordinator membership, same organization, exact facility grant and authorized recipient scope. Return only recipient-scoped handover data. Acknowledgement also requires current handover version, intended delivered recipient and an eligible simulated delivery. Deny without effects if any predicate fails.

## SC-13 M01 provisioning provenance

Owner approved. M01 owns protected operator provenance adjuncts to E02 and E04.
`identity_platform_grants` stores the recipient, issuing operator, issuance
timestamp, version and nullable revocation actor/time. Enforce no self-grant,
paired revocation fields and at most one active grant per recipient.
`identity_enrollments` records one protected membership link, verifying operator,
verification timestamp and evidence UUID. Both use protected foreign keys.
The runtime database role has no write access. Centralized audit remains M02.

## SC-14 M02 shared request counters

Owner approved. M02 owns a separate ephemeral `security_rate_counters` table.
A single digest key identifies each route and budget dimension. The table holds
the window end and count, with an index for expiry maintenance. Atomic upserts
share budgets across API workers. Counters contain no raw source or subject
identifiers. Only the migration role removes expired counters. E05 and E06
retain their approved fields and deny runtime modification and deletion.

E46 expiry is enforced under the D04 M03 amendment. Stamp each new receipt using
the validated deployment policy. Correction leaves expiry unchanged. Rotation
preserves the existing expiry and receipt provenance.
## SC-04 M08 amendment

The owner approved M08 on the `m08` development profile. M08 adds its own
observation and correction records after the accepted MVP migration chain.
The M03 report and M07 incident remain the sources of original evidence and
incident association. The M08 table references those owners and enforces
same-incident correction history. M06 remains deferred under SC-09.
