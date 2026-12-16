# Test inventory and release gates

**DRAFT — PENDING ARCHITECTURE APPROVAL**

All 153 module cases, 73 database cases, 90 API cases and 10 security cases are **NOT EXECUTED**. Preserve their existing identifiers and use the [traceability matrix](../TRACEABILITY_MATRIX.md) as the index. Unit tests isolate owner policies and validators. Integration and database cases exercise transactional writes under real PostgreSQL and PostGIS in isolated test databases. API and security cases verify contracts and permissions. Frontend cases exercise typed clients, translated forms and error states. E2E scenarios join those layers through synthetic workflows. Run affected suites per change and the full regression suite before a release candidate.

| Proposed target | Evaluation |
|---|---|
| 100% approved FR/AC/TC mappings | Static ID and link check |
| Zero failed or unexecuted applicable required tests | Module exit gate with evidence and reviewer |
| Zero real outbound attempts | Isolated mock and egress sentinel |
| Zero duplicate reports and conflicting reservations across 20 paired replays | Parallel fixtures with barriers and post-commit counts |
| Proposed p95 below 500 ms for scoped list reads at 10 concurrent synthetic users | 10-minute run with 1,000 synthetic incidents, fixed image digests and warm-up recorded |
| Core reporting works in English and Tamil by keyboard | Review focus order, labels, announced errors, zoom and language switching in Chromium and Firefox |
| Offline queue survives one reload and interruption after commit | Test one stable UUID, retained state and no false delivery |

Targets await D10 approval. Record fixture version, image digests, command, environment, owner, date and per-test result. Failed tests block exit. Track failed, passed and not executed separately. Acceptance requires reviewed evidence plus documented defects or approved scope exclusions.
