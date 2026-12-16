# Synthetic workflow scenarios

**DRAFT — PENDING ARCHITECTURE APPROVAL**

All proposed runs are **NOT EXECUTED**. Reset only an isolated disposable test or simulation clone. Use fixed clocks, seeded fixtures, English and Tamil content, two organizations, two facility scopes and disabled AI. Each run records expected and observed facts.

| Scenario | Procedure and expected outcome | Existing cases |
|---|---|---|
| QA-01 | Submit one synthetic report twice with unchanged UUID and interrupt after commit. One original. Changed payload conflicts. | DB-TC-048, DB-TC-049, TC-M05-006 |
| QA-02 | Link two reports, reverse one and attempt cross-organization read. Preserve original and history. Deny unauthorized read. | DB-TC-054, DB-TC-059 |
| QA-03 | Race two authorized reservations. At most one active. Age readiness snapshot, fail simulated send and reject wrong version acknowledgement. | DB-TC-055, DB-TC-058, DB-TC-066 |
| QA-04 | Disable AI, submit bilingual keyboard-based report with network loss and expire the session. Core workflow survives. Pause replays on expiry. | TC-M03-001, TC-M03-002, DB-TC-069 |
| QA-05 | Use wrong target identity then valid simulation clone. Abort before contact and verify non-simulation sentinel. | DB-TC-064, DB-TC-071 |
| QA-06 | Fail after consumer commit then redeliver. One visible effect, no duplicate acknowledgement. | DB-TC-062, DB-TC-068 |
