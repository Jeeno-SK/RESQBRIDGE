# Authorization policy

**DRAFT — PENDING ARCHITECTURE APPROVAL**

The [permission matrix](permission-matrix.json) is exhaustive for proposed REST operations. Roles are independent grants and all unspecified actions are denied. A Django session is evidence of identity. Require current account and membership, server-selected scope, matching organization on direct and indirect references and explicit object authority. Public health returns constants and approved guidance returns approved versions only. CSRF bootstrap issues a token. Login is unauthenticated and CSRF protected. Session inspection and logout operate on the caller only. Anonymous intake goes only to one configured synthetic organization. Do not accept client-supplied organization selection without validating active membership.

Reporter access is limited to own reports and AI jobs. Receipt holders may access, rotate or append to the associated report using valid, unexpired, non-revoked proof under the D04 M03 amendment. Volunteers may act only on their own profile and assigned tasks, and only verified adults can receive work. A dispatcher may act only within the authorized incident organization. Responders require scoped workflow access. Hospital coordinators require explicit facility authorization and the intended recipient relationship. Deny whenever an active exact facility grant cannot be verified. Message attempts and acknowledgements require sender or recipient scope for reads and the exact intended recipient for acknowledgements. Auditors have scoped, redacted read access. Administrators cannot change roles or accounts outside delegated scope or self-elevate. Simulation operators require a verified isolated environment and run scope. Deny referrals between organizations until explicitly approved.

Service commands enforce the same policy, including scheduled consumers using narrowly scoped service identities. Check permissions before replay responses and inside transactions. Return 404 for concealed resources, 403 for known forbidden actions and 401 for missing authorization proof. Record redacted denials.

Hospital-side reads require active coordinator membership, same organization, exact facility grant and authorized recipient scope. Return only recipient-scoped handover data. Acknowledgement also requires current handover version, intended delivered recipient and an eligible simulated delivery. Deny without effects if any predicate fails.

Hospital access requires an active organization membership, authorized hospital coordinator role and an explicit grant to the exact facility in the same organization. Deny on any failed check. SC-11 approves E48 under M14.

M14 owns issuance and revocation. Require an authorized organization administrator, validate active coordinator membership and matching hospital organization, and commit the grant change and redacted M02 audit through owner services in one transaction. Serialize concurrent changes and allow one active hospital/membership pair. Revoke once without deleting history. Hospital-side operations check current membership, coordinator role, same organization and exact active grant, then deny when any condition fails.

M14 allows an active authorized organization administrator to provision a synthetic hospital in the server-resolved organization without a pre-existing facility grant. API-089 issues and API-090 revokes audited grants. Issue requires an active coordinator membership in the same organization and rejects a duplicate active pair. Revoke checks that the grant belongs to the path hospital and returns existing revocation without another mutation on authorized replay.

API-008 requires an active identity with an explicit platform grant. The creator
becomes the initial administrator in the same transaction. The grant conveys
creation authority only. Authorized operators audit issuance and cannot grant
themselves access. API-011 and API-012 preserve the last active organization
administrator. API-012 requires an exclusive scoped account. Manage shared
accounts through their scoped memberships.

The restricted identity provisioning command uses an authenticated, explicitly
authorized operator. It records first enrollment only after verification.
API-010 requires an existing non-revoked association in the selected organization.
The PostgreSQL runtime role cannot write operator provenance.

API-013 and API-014 require a live auditor membership in the selected active
organization. Use `X-Organization-ID` when several auditor scopes exist.
Platform-wide events are outside tenant auditor scope. Runtime access may
append evidence and may read it through the scoped services.
