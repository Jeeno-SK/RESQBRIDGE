# Classification and retention proposals

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

All data is synthetic, including restricted fixtures. PostgreSQL is authoritative. Use the catalog purpose for collection and the field dictionary for classification. Store synthetic attachment bytes separately under private, opaque storage keys. Return only authorized projections. Limit device copies to [offline stores](OFFLINE_STORAGE.md) and approved static guidance. Never copy dashboards, message bodies or victim histories to offline storage.

| Code | Access and release | Log policy |
|---|---|---|
| P | Public only after approval of the exact static content version and language | Version identifier only |
| I | Scoped operators and services | Minimal operational codes |
| C | Authorized tenant reviewers only | Redacted correlation and outcome |
| R | Explicit object authority and least privilege | No content, coordinates or identifiers identifying individuals |
| S | Isolated scenario operators only | Synthetic outcome codes only |

## Identity and scope

Use a custom Django account and encoded password with a normalized unique login. Deactivation ends active access and invalidates sessions. Server checks active account, active organization, current role membership and object scope independently. Membership uniqueness permits distinct roles per user and organization. Proposed roles include reporter, simulated dispatcher, simulated responder, hospital coordinator, verified adult volunteer, organization administrator, authorized auditor and simulation operator. Anonymous witness is a separate intake path. No blanket authenticated access. M01 selects one configured active synthetic intake tenant. Fail closed on ambiguity. Cross-tenant associations and unrelated facility access are denied. Any future inter-organization referral requires an explicit grant design under D04.

## Retention codes by owning module

Options pending Step 2.4.5. No legal period is asserted. Deny ordinary delete, update of immutable fields and direct cross-domain writes. Separate lifecycle maintenance from runtime. Delete dependent evidence only through approved ordered purge or reset of an isolated fixture set. Preserve pseudonymous references where history must survive. Never cascade organization, user or incident deletion.

| Code | Minimization and deletion option |
|---|---|
| M00 | Keep minimal event and consumer evidence through the replay window. Remove completed unreferenced records together |
| M01 | Deactivate rather than delete referenced actors. Strip optional identity material on approved retirement |
| M02 | Retain scoped redacted history for an approved review window. Privileged audited purge only |
| M03 | Protect originals and additions together. Revoke expiring receipt proof separately. Remove private synthetic files with approved evidence cleanup |
| M04, M07, M08 | Preserve source, review and unlink provenance through scenario review. Purge the scoped history together |
| M05 | Expire replay keys after reconciliation. Delete local data on expiry or authorized discard |
| M06 | Prefer no audio persistence. Purge provider output after review where authorized. Audio retention and provider exposure require D08 and D04 |
| M09, M15 | Restrict synthetic subject and transfer history to the simulation and approved review window |
| M10 | Retain approval history. Evict withdrawn or expired cache entries |
| M11 | Minimize eligibility evidence. Purge sensitive synthetic profile material after exercise review |
| M12, M13, M14, M16 | Keep attributed workflow history through review and reconciliation, then retire linked fixture set |
| M17 | Store mock codes only and discard attempt detail after fixture review |
| M18 | No persistent application data. Restrict aggregates and suppress identifying results |
| M19 | Reset isolated clones after review. Retain only approved reproducibility evidence |

Backups inherit the strictest included classification. Segregate and expire them under the same approved policy, reapply revocations and cleanup before restored data becomes accessible. Exclude private content from exports by default.

## Audit limits

Append M02 audit and security facts through restricted services. Deny runtime UPDATE and DELETE on evidence tables and protect M03 originals and addenda similarly. For mutable rows restrict columns and enforce owner transition checks. Allow scoped authorized auditors only. Redact metadata before persistence. Exclude passwords, tokens, receipt credentials, session material, request bodies and unnecessary personal or location details. Database administrators and backup operators can alter evidence, so append-only controls are not tamper proof. Audit retention, permitted queries, staff access and failure blocking policy require Step 2.4.5.

E48 retains grant issuance, revocation and authorized actor evidence under the approved audit policy. Revocation updates the active grant once. Reissue creates a new record. Retention duration remains subject to policy approval.
