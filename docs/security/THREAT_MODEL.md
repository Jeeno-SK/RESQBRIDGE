# Assets, boundaries and STRIDE

**DRAFT — PENDING ARCHITECTURE APPROVAL**

Protect account and membership data, browser session and receipt proof, reports and locations, synthetic victim observations, handovers, audit evidence, configuration, dependencies and backups. Boundaries run between browser and HTTPS ingress, ingress and owner services, services and scoped database roles, outbox and consumers, offline device and server, and simulation storage and other environments. Mock adapters receive minimal synthetic inputs. Classify using the [field dictionary](../database/FIELD_SPECIFICATIONS.md).

| ID | STRIDE | Exposure | Proposed mitigation | Test |
|---|---|---|---|---|
| TH-01 | Spoofing | Stolen credentials or proof | Secure session rotation, proof verifier, expiry, rate limiting | SEC-TC-001 |
| TH-02 | Tampering | Unauthorized state or stale concurrent edit | Owner transactions, permission checks, locked state, version comparison | SEC-TC-002 |
| TH-03 | Repudiation | Unattributed decisions and event replay | Redacted actor and correlation evidence, immutable histories | SEC-TC-003 |
| TH-04 | Information disclosure | Foreign organization, leaked logs or browser caches | Scoped reads, deny-by-default, no-store, redaction and device cleanup | SEC-TC-004 |
| TH-05 | Denial of service | Upload size, retries and queue contention | Bounded input, per-principal limits, worker leases and retry budgets | SEC-TC-005 |
| TH-06 | Elevation of privilege | Self-granted roles or forged tenant context | Delegated role grants, no self-elevation, recheck active membership | SEC-TC-006 |
| TH-07 | Tampering and disclosure | Simulation connects outside its boundary | M00 fail-closed database and egress checks, mock-only adapters | SEC-TC-007 |
| TH-08 | Tampering | Dependency poisoning | Locked packages, reviewed upgrades, pinned CI references, scanning and clean rebuild | SEC-TC-008 |
| TH-09 | Elevation of privilege | AI suggestion becomes operational authority | Mock or disabled, explicit human review and owner authorization | SEC-TC-009 |
| TH-10 | Information disclosure | Lost anonymous issuance or offline session | Fail closed, protected proof and fresh authorization | SEC-TC-010 |
