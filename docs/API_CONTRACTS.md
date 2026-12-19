# API contracts

**DRAFT — PENDING ARCHITECTURE APPROVAL**

Use versioned REST APIs under `/api/v1/`.

Use JSON serialization, UUID identifiers and UTC timestamps.

Use OpenAPI as the machine-readable API contract.

Generate frontend API types from the approved API specification.

Use consistent structured error responses containing error code, message, details, retryability and request identifier.

Use a transactional outbox for reliable internal domain events.

Shared outbox infrastructure belongs to M00. M16 owns emergency communication workflows, not the foundational outbox implementation.

Cross-module mutations must pass through the owning module's service interfaces.

## Client obligations

Use Django sessions with CSRF protection. Protect anonymous receipts separately as specified in the [security model](SECURITY_MODEL.md). Reuse the client report UUID on retries. An error's retryability must be distinguishable from receipt. Receipt confirms neither dispatch nor responder action.

Approval of operation owners, paths beneath the version prefix, payloads, status codes, receipt authorization, retry semantics and event contracts remains open. No OpenAPI artifact has been approved.

## Proposed operation owners

These are capabilities only. Internal services are not automatically public routes. M05 reuses M03 submission. M12 records decisions without mutating downstream records. M15 owns handover acknowledgement independently of M16 delivery. Event consumers must be idempotent.

| Owner | Proposed operations |
|---|---|
| [M00](modules/M00-infrastructure.md) | Read liveness and readiness |
| [M01](modules/M01-identity.md) | Sign in and out, inspect session, manage organizations, memberships and account status |
| [M02](modules/M02-security-audit.md) | Query scoped audit and security history. Recording is internal |
| [M03](modules/M03-witness-reporting.md) | Submit report, retrieve protected receipt, append correction, attach synthetic artifact |
| [M04](modules/M04-location-resolution.md) | Record observation, inspect provenance, submit reviewed resolution |
| [M05](modules/M05-offline-sync.md) | Reuse M03 submission and receipt operations. No separate report write endpoint |
| [M06](modules/M06-ai-assistance.md) | Request assistance, review source and suggestion, accept or reject suggestion |
| [M07](modules/M07-incident-reconciliation.md) | Create and inspect incident, list candidates, review links, unlink, transition incident |
| [M08](modules/M08-hazard-intelligence.md) | Record hazard, list observations, review or correct a hazard |
| [M09](modules/M09-victim-management.md) | Create victim, append observation, read scoped history and summary |
| [M10](modules/M10-guidance.md) | Read approved guidance by language and version, review version history, approve publication |
| [M11](modules/M11-volunteer-coordination.md) | Register profile, review qualifications, update availability, assign, acknowledge or cancel task |
| [M12](modules/M12-dispatch-center.md) | Search scoped queue, inspect provenance and timeline, record decision and rationale |
| [M13](modules/M13-resource-coordination.md) | Register synthetic resource, update availability, reserve, acknowledge, release and inspect history |
| [M14](modules/M14-hospital-readiness.md) | Manage synthetic hospitals and capabilities, post snapshots, read readiness and history |
| [M15](modules/M15-hospital-handover.md) | Prepare, amend, inspect, simulate sending and acknowledge a version |
| [M16](modules/M16-communications.md) | Create simulated message, inspect attempts, retry and acknowledge |
| [M17](modules/M17-integration-adapters.md) | Inspect mock health, manage mock configuration, run synthetic validation and inspect attempts |
| [M18](modules/M18-analytics.md) | Read synthetic metrics, definitions and limitations |
| [M19](modules/M19-workflow-simulator.md) | Define scenario, start isolated run, inspect results, reset simulation scope |

## Step 2.4.3 — database proposal

Follow [transaction boundaries](database/TRANSACTIONS.md) and [replay rules](database/OFFLINE_STORAGE.md). Distinguish authorized equivalent retries, conflicting content, stale versions, expired proof and scope denial. No raw credential in a URL or log. Logical references grant no access. Payloads and HTTP mappings remain open.

## Steps 2.4.4–2.4.6

[Operation inventory](api/OPERATIONS.md), [OpenAPI](../contracts/openapi.yaml), [integration contracts](api/INTEGRATION.md) and [API tests](api/API_TESTS.md) are proposed.

Hospital-side reads require active coordinator membership, same organization, exact facility grant and authorized recipient scope. Return only recipient-scoped handover data. Acknowledgement also requires current handover version, intended delivered recipient and an eligible simulated delivery. Deny without effects if any predicate fails.

The anonymous client generates 32 random bytes using a cryptographically secure generator before submission and retains the proof for the retry window in client memory or approved protected storage outside IndexedDB. Send it only over HTTPS in X-Receipt-Proof. The server assigns the configured synthetic intake organization and stores only a scoped keyed SHA-256 verifier. Never echo proof or expose it in URLs, telemetry or logs. Retry with the same UUID, canonical payload and original proof. With valid unrevoked proof, return the existing receipt after a lost response. Changed content conflicts. Missing or invalid proof reveals no report state. Rotation requires valid existing proof and a new independently generated client proof in X-New-Receipt-Proof. Serialize rotation and reject reuse. If both proof and response are lost, fail closed. Separate anonymous recovery is excluded.

M14 owns issuance and revocation. Require an authorized organization administrator, validate active coordinator membership and matching hospital organization, and commit the grant change and redacted M02 audit through owner services in one transaction. Serialize concurrent changes and allow one active hospital/membership pair. Revoke once without deleting history. Hospital-side operations check current membership, coordinator role, same organization and exact active grant, then deny when any condition fails.

M14 allows an active authorized organization administrator to provision a synthetic hospital in the server-resolved organization without a pre-existing facility grant. API-089 issues and API-090 revokes audited grants. Issue requires an active coordinator membership in the same organization and rejects a duplicate active pair. Revoke checks that the grant belongs to the path hospital and returns existing revocation without another mutation on authorized replay.

The M01 amendment uses `X-Organization-ID` for membership and account operations
when multiple administrator scopes exist. The server validates the selection.
API-010 requires an existing non-revoked membership association. First enrollment
uses the operator command outside HTTP. API-008 checks explicit platform
provisioning. API-011 and API-012 require a quoted numeric If-Match version.

M02 history uses the existing API-013 and API-014 result envelopes and
scope-bound cursors. `X-Organization-ID` selects a verified auditor scope.
Session results may include the caller's active auditor organization IDs.
Neither history endpoint exposes stored actor IDs, targets or metadata.
