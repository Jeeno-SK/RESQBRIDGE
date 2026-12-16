# ADR 002 — PostgreSQL and PostGIS

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## Proposed decision

Use PostgreSQL 17 as authoritative storage with PostGIS 3.5 for spatial information.

## Rationale

Location observations and report provenance must remain connected through reconciliation.

## Alternatives requiring evaluation

Which spatial representation and indexing choices support the approved schema?

## Consequences

Verify compatibility in M00. Define a single owner per entity, transactions, constraints, idempotency and reversible report links.

## Step 2.4.3 — database proposal

Evaluate [column and spatial choices](../database/FIELD_SPECIFICATIONS.md) with [migration dependencies](../database/MIGRATION_PLAN.md). Geography 4326 is proposed for metre-based proximity. Test compatibility and index plans before acceptance.
