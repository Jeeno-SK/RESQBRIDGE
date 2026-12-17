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
