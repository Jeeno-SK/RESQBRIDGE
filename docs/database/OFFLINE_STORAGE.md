# Client persistence and server replay

**Approved for the `m05` development profile.** See the [offline policy](../security/DECISIONS.md#approved-m05-offline-policy) for expiry, attempts and proof handling.

[Database overview](../DATABASE_SCHEMA.md)

M05 proposes five Dexie stores in IndexedDB for approved synthetic reporting only. Use one local transaction to move a draft into the queue and initialize metadata. UUID keys are strings, times are UTC instants, counters are nonnegative integers. Local records are restricted and partitioned by current access context. No privileged dashboards, AI jobs, receipt credentials, session secrets or raw attachments.

| Store | Primary key | Local values and lookup | Cleanup |
|---|---|---|---|
| drafts | client_uuid | Minimal editable report, language, updated_at, expires_at index | Remove after safe queue transfer or discard |
| submissions | client_uuid | Frozen approved submission, fingerprint, scoped actor reference, queued_at | Remove payload after confirmed receipt or expiry |
| sync_metadata | client_uuid | State, result reference, error class, expires_at, last change. Index state and expiry | Remove expired records after showing expiry |
| retries | client_uuid | retry_count initially zero, nullable last_attempt_at and next_retry_at index | Clear after receipt, expiry or explicit deletion |
| receipt_refs | client_uuid | Optional non-secret receipt UUID and expires_at. Requires independent proof | Clear on expiry, revocation or logout |

A witness starts Draft by generating a UUID once. Explicit submit freezes the payload as Queued. A single transactional claimant moves due work to Synchronizing. Only authorized M03 confirmation changes it to Server received. Interruption or transient failure returns to Queued with the original UUID, incremented retry count, attempt time and policy backoff. A permanent validation, conflict or authorization error produces Failed. Permit Failed → Queued only after renewed authorization and an unchanged request. Changed content requires a new draft or addendum. Draft, Queued, Failed and interrupted Synchronizing may become Expired. Expired and Server received are terminal locally. Reject other changes. Preserve a minimal last transition and error category until cleanup. Recover abandoned claims on restart, compare server result before retry and never display local work as delivered. No offline guarantee or dispatch claim.

## Intake before M05

M03 alone enforces organization plus client UUID uniqueness and stores a canonical request digest. The server selects a dedicated synthetic intake organization for anonymous users, never a supplied privileged tenant. Compute a versioned keyed digest over normalized intake fields, original source observations and attachment checksums, excluding transport times. Equivalent input under the same authorized scope returns the existing result. Mismatched input conflicts. When proof is missing, disclose no report or credential and do not duplicate intake.

M05 later wraps the same command with idempotency_records scoped by organization, operation, pseudonymous principal and UUID. Reserve the key and store the fingerprint and resulting report in one transaction. Never replay into a different account or organization. Session expiry pauses synchronization for fresh authorization. Remove expired replay metadata only after the approved retry horizon. Report uniqueness survives metadata cleanup. No idempotency ownership transfer to M00 is proposed.

## Receipt protection

The anonymous client generates 32 random bytes using a cryptographically secure generator before submission and retains the proof for the retry window in client memory or approved protected storage outside IndexedDB. Send it only over HTTPS in X-Receipt-Proof. The server assigns the configured synthetic intake organization and stores only a scoped keyed SHA-256 verifier. Never echo proof or expose it in URLs, telemetry or logs. Retry with the same UUID, canonical payload and original proof. With valid unrevoked proof, return the existing receipt after a lost response. Changed content conflicts. Missing or invalid proof reveals no report state. Rotation requires valid existing proof and a new independently generated client proof in X-New-Receipt-Proof. Serialize rotation and reject reuse. If both proof and response are lost, fail closed. Separate recovery without proof requires owner approval.

Owner decision D04/D07 excludes a separate anonymous recovery mechanism. Lost proof fails closed. Response recovery requires original proof plus unchanged submission and authorization.

The service worker caches only the public application shell and its hashed
assets. API responses, attachments, signed-in views and credentials are
excluded. An expired queued payload is purged with its retry and receipt
metadata. A payload-free expiry label remains for up to one additional day.
The server ignores an expired replay record for successful confirmation and
preserves the ledger as evidence pending a server-side retention policy.
