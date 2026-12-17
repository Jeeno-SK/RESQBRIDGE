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
