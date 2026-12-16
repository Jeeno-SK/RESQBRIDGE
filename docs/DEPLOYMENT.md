# Deployment

**DRAFT — PENDING ARCHITECTURE APPROVAL**

Use a modular monolith with clearly defined domain boundaries.

Proposed technology stack:

- Backend: Python 3.12, Django 5.2 LTS, Django REST Framework.
- Frontend: React 19, TypeScript, Vite.
- Frontend runtime: Node.js 22 LTS.
- Database: PostgreSQL 17 with PostGIS 3.5.
- Mapping: Leaflet.
- Offline storage: IndexedDB using Dexie.
- Offline application support: Service Worker and PWA.
- Server state management: TanStack Query.
- Forms and validation: React Hook Form and Zod.
- Internationalization: i18next.
- API documentation: drf-spectacular and OpenAPI.
- Authentication: Django session authentication with CSRF protection.
- Dependency management: uv and npm.
- Containerization: Docker and Docker Compose.
- Version control: Git and GitHub.
- Continuous integration: GitHub Actions.
- Backend testing: pytest and pytest-django.
- Frontend testing: Vitest.
- End-to-end testing: Playwright.
- Code quality: Ruff, ESLint and TypeScript checks.

These are proposed version families, not verified compatibility results. Exact dependency versions must be verified and locked during M00.

## Prototype constraints

Use synthetic data.

Maintain separate simulation storage and configuration.

Disable real emergency communication and external dispatch adapters in the prototype.

Clearly label simulated interfaces and outcomes.

Invalid simulation configuration must fail safely.

No simulation operation may contact real emergency responders.

The [planned layout](MASTER_BLUEPRINT.md) identifies Compose and workflow files. Environment setup, isolation checks, deployment and rollback procedures remain open.

## Steps 2.4.4–2.4.6

[Container runbook](deployment/ENVIRONMENTS.md) and [compatibility evidence plan](deployment/COMPATIBILITY.md). Runtime verification awaits M00.
