# Atomic changes and service boundaries

**DRAFT — PENDING ARCHITECTURE APPROVAL**

[Database overview](../DATABASE_SCHEMA.md)

Use one PostgreSQL transaction for each successful command including corresponding history and M00 outbox rows. Cross-module calls enter authorized owner services on the same connection. Lock referenced rows in consistent module and UUID order, revalidate scope and permissions, compare mutable version and increment it once. Use Django select_for_update inside atomic blocks for competing decisions. Version checks reject stale screens but cannot alone prevent two different reservation inserts. On any failure roll back all listed writes, audit a sanitized denial separately and retry transient contention only with the original operation identity. For append-only commands use a stable command UUID as row ID and compare authorized contents on replay. Never interpret a key as authorization.

## Command boundaries

| Owner and operation | Rows and serialization | Idempotency and failure | Proposed event |
|---|---|---|---|
| M03 create or replay | reports, report_receipts, attachments and optional M05 idempotency_records. Insert under scoped uniqueness then lock the winner on conflict | Compare fingerprint and principal after conflict rollback to savepoint. Reject changed input. No new receipt secret on replay | ReportReceived once |
| M03 correction | Lock report and proof. Insert report_addenda only after author or receipt scope matches | Same report and operation returns existing addendum on equal content. Preserve original on denial | AddendumRecorded |
| M04 review | Lock location_observations and append location_resolutions with next revision | Compare source and reviewer. Reject conflicting revision | LocationReviewed |
| M07 associate or unlink | Lock reports then incidents and active incident_reports. Check match_candidates and reviewer. Append incident_events and M02 audit | Partial uniqueness on report_id prevents two open links. Close only once with actor, time and reason. A later link inserts a distinct row | ReportLinked or ReportUnlinked |
| M07 lifecycle | Lock incidents, validate reviewed evidence, append incident_events with next sequence | Reject stale version or a resolution outside linked evidence. Reversal clears affected current resolution and flags downstream review without erasing history | IncidentChanged |
| M08 and M09 observations | Each owner locks parent incident or victim and appends attributable observations | Require consistent report, incident and victim scope. Corrections reference earlier observations without cycles | HazardReported or ObservationAdded |
| M12 decision | Lock incident for review and append dispatch_decisions | Compare scoped operation ID and rationale. No downstream mutation | DispatchDecisionRecorded |
| M13 reserve | Lock resources, verify dispatch_decisions context, update assignments and append resource_status_events | Two dispatchers serialize on one resource. Winner commits. Loser sees unavailable or hits unique active predicate, rolls back and receives conflict. No automatic alternative | ResourceReserved |
| M13 accept, release or finish | Lock resource and assignment. Persist acceptance actor and time together, then status history | Replaying the same transition returns its recorded outcome. Reject competing transitions or a second active reservation | AssignmentChanged |
| M14 readiness | Lock hospitals. Append readiness_snapshots after coordinator and time checks | Duplicate snapshot ID returns existing evidence. Read newest by observation, creation then UUID | ReadinessUpdated |
| M15 version or amendment | Lock handovers and validate victims, victim_observations, assignments via reviewed decision, hospital and common incident. Append handover_versions with next revision | Unique parent plus revision rejects conflicts. Retain prior versions. Amend only from permitted states | HandoverPrepared |
| M15 send and confirm | Bind message_id once to the version via M16 outcome. Mark sent on simulated send. Lock latest version and parent for handover_acknowledgements | Reject mismatched victim, organization, intended facility, recipient, version or undelivered message. One acknowledgement per version. Failed attempts remain visible through M16 | HandoverAcknowledged |
| M16 queue and attempt | Lock messages by originating event and membership. Persist delivery_attempts and legal transitions | Unique event and recipient plus attempt ordinal. Failed transport remains visible. Never use live channels | MessageDeliveryChanged |
| M16 acknowledge | Lock delivered messages. Verify current recipient membership and insert message_acknowledgements | Unique message prevents repeated effects. No automatic handover acknowledgement | MessageAcknowledged |
| M00 enqueue and consume | Originating owner appends outbox_events with business write. Worker claims due rows. Consumer inserts consumer_receipts alongside local changes | Stable event UUID and unique event plus consumer. Failure rolls back local effect and its receipt together | Original domain event only |

## Relay protocol

Keep aggregate type, UUID, event type, schema version, scope and correlation separate from a small allowlisted JSON object. Never embed relational collections or sensitive bodies. Require due pending or retry work ordered by next_at then creation. Use row locks with skip-locked selection, short leases and a version check on lease completion. Reclaim an expired lease under lock and bump version. Increment attempts on claim. Record redacted failure codes and bounded, policy-driven backoff. Quarantine exhausted failures for authorized replay. Mark done only after every required consumer for that schema version has committed. Crash after commit may cause redelivery. The E47 proposal provides an independent durable replay guard for each consumer. A single processed flag cannot express partial completion. Retain delivery evidence across the replay horizon. No distributed transaction or exactly-once delivery assumption.

## Other owner checks

M01 rechecks active organization and membership. M06 binds source attachment to the same report and separates reviewer decisions from domain mutations. M10 locks the language publication slot and withdraws the previous version before publishing. M11 locks eligibility and checks expiry at assignment. M17 validates only mock references belonging to the same configuration. M19 validates isolation before running and records observed results even when expectations fail. M18 reads scoped projections without writes. M07 closure checks later M13 obligations through an optional owner selector once installed. This must not cause an earlier import or schema dependency.

M14 owns issuance and revocation. Require an authorized organization administrator, validate active coordinator membership and matching hospital organization, and commit the grant change and redacted M02 audit through owner services in one transaction. Serialize concurrent changes and allow one active hospital/membership pair. Revoke once without deleting history. Hospital-side operations check current membership, coordinator role, same organization and exact active grant, then deny when any condition fails.

M14 allows an active authorized organization administrator to provision a synthetic hospital in the server-resolved organization without a pre-existing facility grant. API-089 issues and API-090 revokes audited grants. Issue requires an active coordinator membership in the same organization and rejects a duplicate active pair. Revoke checks that the grant belongs to the path hospital and returns existing revocation without another mutation on authorized replay. Commit the grant mutation and redacted audit in the same transaction.

SC-13 enrollment commits the initial membership, protected evidence reference
and MembershipChanged outbox row together. Organization creation commits the
organization, creator's active administrator membership and outbox row together.
Membership and global account writes serialize against their organization.
Account locks serialize against provisioning in other organizations and platform
grant issuance or revocation.

M12 implements E27 with a unique organization and operation UUID, scoped
incident/organization history indexing, and protected incident and actor
references. The PostgreSQL runtime role can select and insert decisions and
has no update, delete or truncate privilege. The decision, audit record and
outbox event commit atomically under the M07 organization and incident locks.
This implements the M12 decision portion of SC-06.

M16 resolves each approved M12 decision reference to a same-incident,
same-organization `DispatchDecisionRecorded` event and deduplicates by that
event and recipient membership. M00 outbox migration 0003 backfills M15
obligations for legacy delivery events and protects the effective consumer
snapshot from PostgreSQL updates.

M13 snapshots the intended responder as a protected membership reference.
Writes lock the organization and resource before assignment state changes.
The M07 closure check uses the same organization lock and denies closure when
M13 cannot prove there are no open assignments. PostgreSQL enforces one
active reservation per resource independently of the application locks.
