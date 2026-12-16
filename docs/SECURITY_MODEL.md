# Security model

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## Access and privacy

Use Django sessions with CSRF protection.

Use server-side authorization, least privilege, secure session management, CSRF protection, input validation, organization-level access controls and audit trails.

Do not expose sensitive information through public APIs or logs.

Anonymous report receipt access must use an appropriately protected receipt mechanism.

Detailed actor permissions, tenant assignment, receipt authorization and data retention rules require further specification.

## Human oversight

AI is an optional assistive capability.

Permitted prototype functions include transcription, translation, structured information extraction and human-reviewed suggestions.

AI must not independently diagnose medical conditions, dispatch responders, assign real volunteers or issue authoritative emergency decisions.

AI failure must not prevent the core reporting workflow.

Use mock, disabled or appropriately approved AI providers.

## Simulation

Use synthetic data.

Maintain separate simulation storage and configuration.

Disable real emergency communication and external dispatch adapters in the prototype.

Clearly label simulated interfaces and outcomes.

Invalid simulation configuration must fail safely.

No simulation operation may contact real emergency responders.

M11 tasks remain simulated. M10 uses only approved static content. A server receipt never confirms dispatch.

## Step 2.4.3 — database proposal

Apply [classification and lifecycle](database/DATA_LIFECYCLE.md), [receipt proof](database/OFFLINE_STORAGE.md) and [database isolation](database/SIMULATION_ISOLATION.md). D04 and D08 still require Step 2.4.5 approval for roles, intake tenant, proof recovery, retention, audio, providers, audit scope and backups.

## Steps 2.4.4–2.4.6

Use the draft [permissions](security/PERMISSIONS.md), [threat model](security/THREAT_MODEL.md), [controls](security/CONTROLS.md), [decisions](security/DECISIONS.md) and [tests](security/SECURITY_TESTS.md).

Hospital-side reads require active coordinator membership, same organization, exact facility grant and authorized recipient scope. Return only recipient-scoped handover data. Acknowledgement also requires current handover version, intended delivered recipient and an eligible simulated delivery. Deny without effects if any predicate fails.

The anonymous client generates 32 random bytes using a cryptographically secure generator before submission and retains the proof for the retry window in client memory or approved protected storage outside IndexedDB. Send it only over HTTPS in X-Receipt-Proof. The server assigns the configured synthetic intake organization and stores only a scoped keyed SHA-256 verifier. Never echo proof or expose it in URLs, telemetry or logs. Retry with the same UUID, canonical payload and original proof. With valid unrevoked proof, return the existing receipt after a lost response. Changed content conflicts. Missing or invalid proof reveals no report state. Rotation requires valid existing proof and a new independently generated client proof in X-New-Receipt-Proof. Serialize rotation and reject reuse. If both proof and response are lost, fail closed. Separate anonymous recovery is excluded.

Hospital access requires an active organization membership, authorized hospital coordinator role and an explicit grant to the exact facility in the same organization. Deny on any failed check. SC-11 approves E48 under M14.

M14 owns issuance and revocation. Require an authorized organization administrator, validate active coordinator membership and matching hospital organization, and commit the grant change and redacted M02 audit through owner services in one transaction. Serialize concurrent changes and allow one active hospital/membership pair. Revoke once without deleting history. Hospital-side operations check current membership, coordinator role, same organization and exact active grant, then deny when any condition fails.

M14 allows an active authorized organization administrator to provision a synthetic hospital in the server-resolved organization without a pre-existing facility grant. API-089 issues and API-090 revokes audited grants. Issue requires an active coordinator membership in the same organization and rejects a duplicate active pair. Revoke checks that the grant belongs to the path hospital and returns existing revocation without another mutation on authorized replay.
