# M10 — General First-Response Guidance

**Approved for the `m10` development profile. Owner acceptance tracked separately.**

## 1. Module identifier and name

M10 — General First-Response Guidance

## 2. Purpose and objectives

Publish reviewed bilingual static information with visible limitations.

## 3. Problem addressed

Draft or outdated translations could be mistaken for approved guidance.

## 4. Functional responsibilities

**Service boundary.** Static approved material only.

- Present approved static safety information.
- Support English and Tamil content.
- Maintain content versions and approval metadata.
- Make prototype limitations explicit.
- Direct real emergencies toward official emergency services.
- Cache the fixed bilingual prototype and official-services notices. Published articles require online access.

## 5. Explicit exclusions

Do not generate personalized medical advice, hazardous rescue procedures or AI-generated emergency instructions.

## 6. Actors and authorized users

Readers and authorized content reviewers. These are candidate actors. D04 governs authorization and organization scope.

## 7. Functional requirements with unique identifiers

- **FR-M10-001** — Present approved static safety information. Only the approved article appears.
- **FR-M10-002** — Support English and Tamil content. Available approved text displays and missing text is explicitly identified.
- **FR-M10-003** — Maintain content versions and approval metadata. Both versions retain their respective approval records.
- **FR-M10-004** — Make prototype limitations explicit. Prototype limitations are visible before content is used.
- **FR-M10-005** — Direct real emergencies toward official emergency services. Both direct real emergencies to official services without initiating contact.
- **FR-M10-006** — Provide approved cached content where appropriate. Only content approved for caching is visible.

## 8. Mandatory implementation prerequisites

M00, M02.

## 9. Optional runtime integrations

Approved cache where available. No M05 dependency.

## 10. Backend components and proposed files

Under `backend/apps/guidance/` use `__init__.py`, `apps.py`, `services.py` (publish_version), `selectors.py`, `serializers.py`, `permissions.py` and `tests/`. Use `models.py` and `migrations/` for owned records and `events.py` for internal signals. Expose the operations below through `views.py` and `urls.py`.

## 11. Frontend components and proposed files

Under `frontend/src/features/guidance/` propose `components/ArticleView.tsx`, `hooks.ts`, `types.ts` for view state and `tests/`. Use `api.ts` with generated contract types. Keep the reader view scoped to returned data. Provide `pages/` for the full workflow.

## 12. Database entity ownership

guidance_articles, guidance_versions. Use owner services for all changes and approved selectors for cross-domain reads. See [ownership](../DATABASE_SCHEMA.md).

Proposed [database inventory](../database/ENTITY_CATALOG.md) — guidance_articles, guidance_versions. Apply the [phase graph](../database/MIGRATION_PLAN.md) and [owner transaction rules](../database/TRANSACTIONS.md).

## 13. Proposed API operations

Read approved guidance by language and version, review version history, approve publication. See [contract conventions](../API_CONTRACTS.md). See the [OpenAPI contract](../../contracts/openapi.yaml) for specified operations and schemas.

## 14. Internal service interfaces and domain events

Proposed services — `publish_version`, `select_approved`, `check_cache_eligibility`.

Event boundary — GuidanceVersionApproved. Use M00 for durable events. Consumers must be idempotent. No reverse imports.

## 15. Processing workflow and applicable state transitions

Draft → approval → publication → replacement with retained history.

## 16. Input validation and error handling

Check approval metadata and language independently before display. Follow the shared structured error convention for API failures.

## 17. Security, privacy and safety requirements

Use synthetic data and server-side checks for protected operations. Redact sensitive data. M00 isolation must precede any communication. Disable real emergency integrations and label simulations. AI cannot authorize decisions.

- Only approved content is published.
- Content versions remain traceable.
- Missing translations are handled transparently.
- Unapproved content is not displayed.

## 18. Failure handling and recovery behavior

Show unavailable translation clearly and withhold unapproved cached versions. Retain prototype notice.

## 19. Test cases and measurable acceptance criteria

Use isolated synthetic fixtures. See the [test plan](../TEST_PLAN.md) and the [M10 acceptance record](../deployment/M10_ACCEPTANCE.md).

- **TC-M10-001** (FR-M10-001) — Publish an approved and an unapproved fixture. **AC-M10-001** — Only the approved article appears.
- **TC-M10-002** (FR-M10-002) — Request English and Tamil including a missing translation. **AC-M10-002** — Available approved text displays and missing text is explicitly identified.
- **TC-M10-003** (FR-M10-003) — Replace an approved version and inspect history. **AC-M10-003** — Both versions retain their respective approval records.
- **TC-M10-004** (FR-M10-004) — Open the guidance view directly. **AC-M10-004** — Prototype limitations are visible before content is used.
- **TC-M10-005** (FR-M10-005) — Inspect the emergency notice in both languages. **AC-M10-005** — Both direct real emergencies to official services without initiating contact.
- **TC-M10-006** (FR-M10-006) — Open the cache offline with an unapproved fixture. **AC-M10-006** — Only content approved for caching is visible.

## 20. Completion checklist and unresolved decisions

- [x] Approve tenant ownership, publication and cache policy, API amendments and `m10` development scope.
- [ ] Verify prerequisites, owner access and ArticleView workflow against approved contracts.
- [ ] Run all mapped cases and required regression checks. Record evidence and resolve failures before completion.

Baseline [REST operations](../api/OPERATIONS.md) API-042, API-043, API-044, API-045, API-046 and [service contracts](../api/INTEGRATION.md) use the [permission matrix](../security/PERMISSIONS.md) and [quality gates](../testing/INVENTORY.md).
