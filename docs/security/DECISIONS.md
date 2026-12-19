# Security decisions for owner review

**DRAFT — PENDING ARCHITECTURE APPROVAL**

| ID | Decision | Draft position and alternative | Approval needed |
|---|---|---|---|
| SEC-D01 | D04 anonymous recovery | Client-generated proof supports recovery after response loss. Lost proof fails closed. Separate anonymous recovery is excluded | Security and product |
| SEC-D02 | D04 organization access | Same-tenant only. A dedicated intake tenant cannot share incident records. Consider explicit referral grant with expiry and audit | Architecture, privacy and security |
| SEC-D03 | D04 hospital authority | Require active membership, coordinator role and explicit facility grant. SC-11 and E48 owner approved | Security and hospital workflow |
| SEC-D04 | D05 receipt and outbox additions | Owner approved E46 receipt verifier and E47 consumer ledger | Data architecture |
| SEC-D05 | D03 isolation | Four independently credentialed environments with explicit egress denial. Evaluate separate infrastructure for simulation | Infrastructure and security |
| SEC-D06 | D04/D08 retention and providers | Expiry and approval-based cleanup. Default mock or disabled providers and no retained audio | Privacy and safety |

Owner approved client-generated proof, strict tenant isolation and narrow handover authorization, isolated databases and mock adapters, optional human-reviewed AI, and D09/runtime D10 deferral. Detailed choices remain pending where identified. A lost creation response can be recovered using retained original proof. Session expiry pauses offline operations. Require the same scoped account to resume. Partition local stores by scope, minimize drafts, clear protected data on logout or expiry and never persist proof or privileged dashboards.


## D04 M01 amendment

The owner approved server enforcement of a 30-minute idle timeout and an 8-hour
absolute session lifetime. Organization creation requires an explicit platform
administrator grant. Provision the organization and its initial administrator
membership in one transaction. Public organization registration is prohibited.
The platform creation grant conveys no unrestricted cross-organization access.

The owner approved the creating platform administrator as the initial organization
administrator. Authorized operators explicitly provision platform grants, record
each issuance for audit and cannot self-assign. Global account status changes
require authority over the account's exclusive organization. A shared account
can be managed through its scoped memberships. Prevent privilege escalation and
reject changes that would remove or deactivate the last active administrator.

The owner approved transactional first enrollment by an authorized operator
after verifying an account's association with the organization. The enrollment
records the actor, time and evidence reference. API-010 retains its scoped
target requirement. Arbitrary account IDs cannot establish scope.

The owner approved protected M01 platform-grant issuance and revocation
provenance through an operator-only command. Retain recipient, issuing operator,
issuance timestamp, revocation timestamp and revoking operator. Grant status is
derived from the revocation fields. The runtime role can read these records for
authorization and cannot modify them. Centralized audit remains owned by M02.
See [SC-13](../database/SCHEMA_CHANGE_REGISTER.md#sc-13-m01-provisioning-provenance).

## D04 M02 amendment

The owner approved mandatory synchronous audit evidence for M01 organization
bootstrap, membership creation and changes, account status changes, verified
enrollment, and platform grant issuance and revocation. Evidence joins the owner
transaction through the common audit interface. Failed mandatory persistence
rolls back the mutation and returns a safe service error. A separately recorded
security denial keeps its original outcome on evidence failure and emits a
redacted operational alert. M01 retains identity and provenance ownership.
M02 retains centralized evidence. Existing M01 outbox contracts and consumer
authorizations remain unchanged.

The owner approved shared atomic counters and validated deployment budgets by
route, source, actor, and applicable organization. Recover the peer address
from forwarded data only for explicit trusted proxies. Return 429 with
Retry-After for excess and 503 when enforcement is unavailable. Independently
verify expiry, concurrency, scope isolation and dependency failure. See
[SC-14](../database/SCHEMA_CHANGE_REGISTER.md#sc-14-m02-shared-request-counters).

## D04 M03 amendment

The owner approved API-018 corrections with valid, unexpired, non-revoked
receipt proof for the associated report. Append corrections under a stable
operation ID. Preserve the report, the correction's receipt or account
provenance, and the mandatory redacted audit row. Unauthorized, expired and
revoked proof cannot reveal or change protected state. Corrections cannot
extend receipt validity.

E46 uses a validated deployment lifetime with a 24-hour synthetic default.
Enforce expiry and revocation on the server. Keep receipt credentials out of
URLs, logs, audit evidence, and responses. Lost or invalid proof fails closed.

### Approved M03 API-019 amendment

The owner approved a required declared media type of `image/png` or
`image/jpeg` and a 16,000,000 decoded-pixel limit. Keep the existing 1 MiB
decoded-file cap. Check signature, decoded format and dimensions before full
pixel decoding. Publish only successfully re-encoded pixels without source
metadata. Keep API-019 session, CSRF, reporter ownership and organization
checks. Pillow is approved subject to compatibility and advisory verification.
See [API-019](../../contracts/openapi.yaml) and [controls](CONTROLS.md).

### Approved M04 API amendment

API-021 exposes original report location, normalized evidence and the latest
reviewed location to active same-organization dispatchers. API-022 identifies
the linked report, observation, reviewer and appended revision. Keep both
projections scoped to the source report's organization. API-020 and API-022
accept accuracy from 0 through 99,999,999.99 metres at centimetre precision.
An unknown point has no accuracy, and an unknown accuracy remains null.
The approved E10/E11 schema and immutable M03 source evidence are preserved.

### Approved M07 reconciliation amendment

Generate explainable same-organization suggestions with validated deployment
windows of 250 metres and 30 minutes by default. A missing coordinate or
observation time requires human review and supporting recorded evidence.
Uncertainty is explanatory and cannot expand the distance window.
API-029 adds report provenance, incident history and reconciliation history.
API-030 adds scoped candidate references, measured differences, uncertainty
and evidence conflicts. Reads remain free of domain writes. Candidate acceptance
requires an explicit active link reviewed by a dispatcher.

Resolved incidents cannot close until an authorized assignment check confirms
no open assignments. M13 owns that integration. M07 does not infer assignment
state from missing modules. Original M03 reports and M04 location evidence
remain with their owners.

## Approved M05 offline policy

The owner approved D04/D05/D07 for M05. Drafts and queued payloads expire 24
hours after draft creation. The queue permits five automatic attempts with
bounded backoff before asking for a manual retry within that window. Replay
requires the original account and organization, or the original anonymous
proof held in page memory. If the anonymous request may have reached the
server and the original proof is lost, the queue fails closed. Explicit
logout clears the account's protected local data. Expired sessions pause
replay until the original account and organization are authorized again.

API-015 accepts the approved optional `X-Report-Replay-Principal` header in
the `m05` profile over HTTPS. The expected account UUID or `anonymous` must
match the live identity on the same intake request. An authenticated replay
also supplies the existing `X-Organization-ID` scope. M03 applies its
existing membership, receipt, evidence, audit, and deduplication rules.
Dexie 4.2.1 is approved and locked for the IndexedDB stores.

## Approved M08 authorization and provenance

API-035 through API-037 require an active dispatcher membership in the
selected organization. The API-036 incident filter and all hazard references
are scoped to that organization. A referenced witness report requires an
active M07 link to the incident at capture time. Later unlinking preserves
historical attribution. A correction references an observation in the same
incident and creates a new reported observation. Human review changes only
the review state and attribution with an ETag precondition. Audit and outbox
records commit with the hazard write and carry identifiers. M06 integration
remains deferred.

## Approved M09 authorization

M09 resolves an incident tenant from the owner record. An explicitly
selected organization must match. Dispatchers need an active membership
in that tenant. Responders need the exact active M13 membership named by
an accepted or active assignment they accepted for that incident. Loss of
assignment or membership removes access. A victim append requires the
expected incident and rejects mismatches. M09 events and audit metadata
exclude aliases and observation text.

## Approved M10 publishing and offline policy

The owner approved same-tenant administration, with a server-selected
synthetic organization as the public publisher. Public responses omit the
reviewer's identity. An administrator must approve each translation before
publication, and changing the current publication keeps older approval
records. Published content is served online so withdrawals take effect on
the next read. Only the fixed bilingual notices are cached for offline use.

## Stage 3 integration

Stage 3 retains the individually approved M05 replay boundaries, M08
dispatcher scope, M09 exact assignment predicate and M10 public publisher
scope. The communication worker uses actual receipts with M15 deferred.
The owner accepted inclusion of all four modules and the redesigned workspace
in the integration PR. Release acceptance is pending integrated verification
and owner review.
