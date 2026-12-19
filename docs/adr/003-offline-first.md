# ADR 003 — Offline first

**Accepted. M05 development implementation follows the [approved offline policy](../security/DECISIONS.md#approved-m05-offline-policy).**

## Decision

Support offline report drafting and queued submission.

Generate a client report UUID before submission.

Persist queued reports in IndexedDB.

Retries must reuse the same client report identifier.

Distinguish these client states:

- Draft.
- Queued.
- Synchronizing.
- Server received.
- Failed.
- Expired.

A locally saved or queued report must never be represented as successfully delivered.

A server receipt must never be represented as confirmation of emergency responder dispatch.

Offline delivery is not guaranteed.

## Rationale

Witnesses need to draft and queue reports without connectivity.

## Alternatives requiring evaluation

Which retry, expiry and conflict policies preserve the same report identity?

## Consequences

Use Dexie with IndexedDB and PWA service worker support. Coordinate local retention and session expiry with access controls.

## Step 2.4.3 — database proposal

Review [five local stores and protected replay](../database/OFFLINE_STORAGE.md). M03 remains independently unique and M05 owns retry records. No transfer to M00.

The anonymous client generates 32 random bytes using a cryptographically secure generator before submission and retains the proof for the retry window in client memory or approved protected storage outside IndexedDB. Send it only over HTTPS in X-Receipt-Proof. The server assigns the configured synthetic intake organization and stores only a scoped keyed SHA-256 verifier. Never echo proof or expose it in URLs, telemetry or logs. Retry with the same UUID, canonical payload and original proof. With valid unrevoked proof, return the existing receipt after a lost response. Changed content conflicts. Missing or invalid proof reveals no report state. Rotation requires valid existing proof and a new independently generated client proof in X-New-Receipt-Proof. Serialize rotation and reject reuse. If both proof and response are lost, fail closed. Separate recovery without proof requires owner approval.
