# RESQBRIDGE v1.0.0-architecture

**OWNER APPROVED ? v1.0.0-architecture**

## Accepted decisions

- Synthetic coordination, strict same-tenant access, server-controlled anonymous intake, optional human-reviewed AI and mock-only isolated simulation.
- Active membership, authorized hospital coordinator role and exact facility grants for hospital access. SC-11 authorizes E48 under M14.
- Client-generated receipt proof and verifier-only storage. Lost response recovery requires original proof and unchanged submission. Lost proof fails closed.
- Owner approved E46 report_receipts, E47 consumer_receipts and E48 hospital_access_grants. M00 owns outbox infrastructure, M07 the UIR and M16 simulated communications.
- Use scoped versioned events and at-least-once delivery with idempotent effects. Retain the existing M00?M19 order.

## Scope and exclusions

The [module registry](MODULE_REGISTRY.md), [schema catalog](database/schema-catalog.json), [HTTP contract](../contracts/openapi.yaml), [event catalog](../contracts/events/event-catalog.json), [permission matrix](security/permission-matrix.json) and [traceability matrix](TRACEABILITY_MATRIX.md) define the approved baseline. No real dispatch, real provider communications, autonomous diagnosis, cross-tenant referral or anonymous recovery after proof loss. Hospital access denies by default until explicit grants can be verified.

## Deferred gates and change control

[D09 and runtime D10](deployment/COMPATIBILITY.md) require M00 acceptance evidence. Later-module checks run during their authorized phases. Tests are NOT EXECUTED. Record material changes in the relevant decision register with linked requirements, contracts and tests. Obtain explicit owner authorization and repeat targeted validation before including changes in the baseline. Git execution and each implementation phase require separate authorization.

SC-12 approves synthetic hospital provisioning by organization administrators, audited M14 grant issuance and revocation, and separate read and acknowledgement predicates. The owner approved the corrected manifest.


The owner approved the [D04 M01 amendment](security/DECISIONS.md#d04-m01-amendment)
covering session limits and organization provisioning. The owner also approved [SC-13](database/SCHEMA_CHANGE_REGISTER.md#sc-13-m01-provisioning-provenance)
for verified enrollment and local grant provenance. The v1.0.0 manifest records
the original approved snapshot.

The owner approved the [D04 M02 amendment](security/DECISIONS.md#d04-m02-amendment)
and [SC-14](database/SCHEMA_CHANGE_REGISTER.md#sc-14-m02-shared-request-counters)
for transactional identity audit and shared request protection.


## Approved hackathon MVP release profile

The owner approved the [nine-module profile](HACKATHON_MVP_PROPOSAL.md) and
its implementation order. A deferred migration phase may be skipped only
after dependency closure, migration integrity and future upgrade compatibility
are verified. The full 20-module baseline remains authoritative for the full
profile.

The owner approved release-profile-aware outbox consumption for M16. Declare
enabled and deferred consumers explicitly in validated release configuration.
M15 is deferred in the MVP profile and mandatory in the full profile.
Preserve `MessageDeliveryChanged`, its history, retries and idempotency.
Require real receipts for all mandatory consumers enabled in an event's release
profile. Invalid configurations and missing enabled consumers must fail safely.
See the [M16 profile requirements](modules/M16-communications.md#release-profile-consumption).

The owner approved the [D04 M03 amendment](security/DECISIONS.md#d04-m03-amendment)
for receipt-bound append-only correction and a validated receipt lifetime.
The [API-019 amendment](security/DECISIONS.md#approved-m03-api-019-amendment)
governs declared image types and the decoded pixel limit.

The owner approved the [M04 API amendment](security/DECISIONS.md#approved-m04-api-amendment)
for the scoped location projection and database-sized accuracy limit.

The owner approved the [M07 reconciliation amendment](security/DECISIONS.md#approved-m07-reconciliation-amendment)
for matching windows, protected reviewer projections and the closure guard.

## M05 development profile

The owner approved a distinct `m05` development release profile and the M05
replay ledger under SC-03. The `m05` profile adds M05 after the accepted M13
bootstrap and uses the same M16 consumer obligations as `mvp`. The original
nine-module release remains available as `mvp`. Existing outbox obligations
stay immutable, and `full` continues to require M15 for delivery changes.
See the [M05 specification](modules/M05-offline-sync.md) and
[offline policy amendment](security/DECISIONS.md#approved-m05-offline-policy).

## M08 development profile

The owner approved the `m08` profile on the accepted nine-module baseline.
It adds M08 after M13 and uses the MVP mock M16 consumer obligations. The
stable `mvp` path continues through M13, and `full` still requires M15 for
delivery change events. The owner also approved returning incident, report
and correction references from API-035 through API-037 and adding the
incident filter to API-036. Dispatcher access and same-tenant checks apply
to each reference. M08 records human review and defers the optional M06
integration until M06 exists.

## M09 development profile

The owner approved `m09` on the accepted nine-module baseline. M09 adds
two append-only evidence tables after M13. It uses the accepted MVP mock
outbox consumer obligations. Active dispatchers access incidents in their
own organization. Responders need their exact active M13 membership on an
accepted or active assignment for the incident.

The owner approved incident-scoped victim listing (API-092), expected
incident IDs on API-040, scoped references, and `incident_id` on the
already-authorized API-091 assignment detail in `m09`. Preparing an
incident-local summary uses API-039 and API-041. M15 owns handover versions.

## M10 development profile

The owner approved `m10` on the accepted MVP. Articles belong to an
organization and versions inherit that scope. Active administrators use
the existing organization access rule for authoring and review. Public reads
use one server-configured synthetic publisher. API-093 lists articles for
authorized editors. Public responses exclude private approval metadata.

Offline access is limited to the fixed bilingual prototype and official
services notices. Published articles stay online-only to preserve withdrawal.
Demo articles contain non-operational synthetic text. Real guidance requires
approved source text and translations before publication.

## Stage 3 cumulative release profile

The owner approved integrating the four development modules and the redesigned
MVP workspace on the accepted `develop` baseline. The `stage3` profile enables
M00?M05, M07?M10, M12, M13 and M16. M06, M11, M14, M15, M17, M18 and M19
are deferred. The `mvp` and four standalone profiles remain selectable.
Stage 3 uses the MVP delivery obligations, actual outbox consumer receipts
and mock-only communications. Bootstrap applies the MVP migration chain
followed by the four additive owner migrations. The M05 public shell and
M10 offline notice workers have separate navigation handling.
See the [Stage 3 runbook](deployment/STAGE3_RUNBOOK.md).
