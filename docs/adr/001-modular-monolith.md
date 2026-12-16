# ADR 001 — Modular monolith

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## Proposed decision

Use a modular monolith with domain services and owner-mediated mutations.

## Rationale

The UIR spans multiple domains whose responsibilities must remain distinct.

## Alternatives requiring evaluation

Which domain boundaries and shared services best preserve ownership?

## Consequences

M00 supplies the transactional outbox. M16 handles emergency communication workflows. Domain applications and features follow the blueprint layout.
