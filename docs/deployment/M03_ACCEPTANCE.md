# M03 acceptance evidence

**Local acceptance passed.** M03 was implemented on `m03/witness-reporting`
from accepted M02 revision `4bcbc88`. Hosted checks and integration are tracked
on the M03 pull request.

| Gate | Observed result |
| --- | --- |
| TC-M03-001, 002 and 007 | Two live HTTPS runs in both Chromium 160.0.8195.19 and Firefox 162.0. Keyboard intake, English/Tamil preservation, draft and server receipt passed. |
| TC-M03-003, 004 and 005 | Backend validation rejected the negative estimate and persisted the corrected submission, uncertainty and attributed hazard. |
| TC-M03-006 | PostgreSQL clean install and M02 upgrade passed, including repeat migration, geography, runtime permissions and eight concurrent replays producing one original, receipt and outbox event. |
| TC-M03-008 and API-019 | PNG and JPEG acceptance, metadata stripping, authorization, CSRF, size and pixel limits, format mismatch, malformed image, replay and audit rollback passed. Live PostgreSQL and private volume checks verified eight browser uploads, including scope, file mode, digest and redacted audit evidence. |
| TC-M03-009 and 010 | Append-only correction, receipt access and rotation passed in both browsers. Backend tests covered missing, wrong, expired and revoked proof, replay and rollback. |
| M00–M02 regression | PostgreSQL spatial/outbox, identity and security fixtures, M01 and M02 migration checks, four-environment isolation, restore and rollback, and M00–M02 browser checks passed. The migration harnesses use historical model graphs when cleaning fixtures before M03 exists. |
| Static and unit checks | 54 backend pytest cases, Ruff lint and format, Django migration drift, frontend build, ESLint, and six Vitest cases passed. |

Pillow 13.0.0 was hash-locked and installed on Windows and Linux with Python
3.12. The OSV lookup returned zero published findings for that exact version.
The image loader opens only the declared PNG or JPEG format. See the
[release package](https://pypi.org/project/pillow/13.0.0/) and
[approved amendment](../security/DECISIONS.md#approved-m03-api-019-amendment).

API-019 requires a signed-in reporter, HTTPS, CSRF, active membership and
ownership in the selected organization. Rejected bytes are discarded. Each
isolated Compose project mounts a private attachment volume for sanitized
bytes, with existing E09 metadata and the redacted audit record in PostgreSQL.
An interruption between file publish and database commit can leave an
unreferenced private file. An identical retry reuses its opaque key.

Repeat with separate disposable PostgreSQL projects for the clean and
upgrade modes of `tests.postgres_witness_acceptance`. Run
`frontend/scripts/witness-live-smoke.mjs` twice against HTTPS loopback using
a dedicated proxy IP trusted by the API, no real integrations, one synthetic
intake organization and a synthetic reporter with active membership. Set
`RESQ_BROWSER_URL`, `RESQ_M03_REPORTER` and `RESQ_M03_PASSWORD` in the
local test shell. The initial subnet collision was resolved using an unused
subnet without removing any existing network or volume.
