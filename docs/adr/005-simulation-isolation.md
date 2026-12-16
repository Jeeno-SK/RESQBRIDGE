# ADR 005 — Simulation isolation

**DRAFT — PENDING ARCHITECTURE APPROVAL**

## Proposed decision

Use synthetic data.

Maintain separate simulation storage and configuration.

Disable real emergency communication and external dispatch adapters in the prototype.

Clearly label simulated interfaces and outcomes.

Invalid simulation configuration must fail safely.

No simulation operation may contact real emergency responders.

## Rationale

The research prototype has no authorization for real emergency service integration.

## Alternatives requiring evaluation

Which storage and configuration separation options can fail safely?

## Consequences

Isolation applies throughout development. M19 scenarios cannot enable real dispatch through M16 or M17.

## Step 2.4.3 — database proposal

Review [four isolated database targets](../database/SIMULATION_ISOLATION.md). M00 must prevent unsafe startup. M19 reset privileges stop at disposable simulation scope.
