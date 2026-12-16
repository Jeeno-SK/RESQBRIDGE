# Compatibility and evidence plan

**DRAFT — PENDING ARCHITECTURE APPROVAL**

Status for each runtime combination is **NOT VERIFIED**. M00 checks clean builds, exact locks, migration order, extension behavior, healthy containers and supported browsers. Record host architecture, container digests, exact dependency versions and actual output.

## Mandatory M00 acceptance gates

The owner approved deferral of D09 and D10 runtime verification to M00. All gates below are **NOT EXECUTED**. Use isolated synthetic fixtures and record commands, versions, fixture references, expected and actual results, and reviewer evidence.

| Gate | Pass criterion |
|---|---|
| Pinned builds and locks | Two clean builds resolve the same exact versions from reviewed locks and image digests. Dependency installation and compilation exit successfully with zero lockfile changes. |
| Django bootstrap and migrations | A clean database accepts the authorized M00 migration set in order, with zero pending M00 migrations on rerun. The migration plan produces no default user table and defers custom-user-dependent migrations to M01. |
| PostgreSQL and PostGIS | Version queries match the approved pins. PostGIS is enabled before spatial migrations. A synthetic SRID 4326 fixture returns the expected proximity result and rejects invalid coordinates at the documented validation boundary. |
| Compose and environment identity | Each declared environment reaches readiness with its own database identity and scoped role. A mismatched identity or stopped dependency denies readiness and blocks writes or worker startup as applicable. |
| Browser compatibility | The M00 shell loads in recorded Chromium and Firefox versions with zero uncaught errors. Keyboard navigation and English/Tamil locale switching pass the shell smoke checklist. |
| Backup, restore and rollback | Restore an isolated synthetic snapshot and match expected row counts and fixture checksums. Recover the last known working M00 release and pass health checks. Other environment sentinels remain unchanged. |
| Fail-closed egress | Inject an invalid database identity and real-adapter settings independently. Both are rejected before execution. The network sentinel observes zero real emergency communication attempts. |
| Runtime test evidence | All applicable M00 checks pass with zero failures and zero unexecuted required cases. Record checks requiring later modules against those modules’ acceptance gates. |

Use the official release and feature references for planning. These do not demonstrate that the pinned combination works in this repository.

- [Django 5.2 release notes](https://docs.djangoproject.com/en/5.2/releases/5.2/)
- [PostgreSQL 17 documentation](https://www.postgresql.org/docs/17/)
- [PostGIS 3.5 documentation](https://postgis.net/docs/manual-3.5/)
- [Node.js 22 release information](https://nodejs.org/en/blog/release/v22.0.0)
- [Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/)
