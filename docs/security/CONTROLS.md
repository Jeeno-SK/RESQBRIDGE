# Defensive security controls

**DRAFT — PENDING ARCHITECTURE APPROVAL**

Enforce TLS at ingress, secure HttpOnly session cookies with SameSite=Lax, explicit allowed hosts and same-origin CSRF checks for unsafe requests including login. Use Django password hashing and rotate sessions at login or privilege change. Revoke sessions on account disable and recheck membership on every protected operation. Enforce a 30-minute idle timeout and an 8-hour absolute lifetime on the server. Privileged reauthentication policy remains D04.

Validate fields, types, enums and scoped keys server-side. Apply proposed 1 MiB decoded synthetic attachment cap, allow PNG and JPEG only after type and signature agreement, re-encode and strip metadata, store privately, quarantine failed checks and serve only through authorized access. Limit request bodies at ingress and app. Enforce validated per-route, actor, source and applicable organization budgets with 429 and Retry-After under the D04 M02 amendment. Avoid exposing whether accounts or receipt records exist.

Keep credentials in the environment’s managed secret mechanism. Use separate least-privilege runtime, migration, monitoring and reset roles. No superuser privileges at runtime. Redact proof, password, cookie, private content, coordinates and raw bodies before audit or telemetry. Apply the [retention and backup rules](../database/DATA_LIFECYCLE.md). Approve retention and key rotation policy before deploying any persistent demonstration.

Default AI to disabled or mock. No provider credentials or real subject data in fixtures. Verify proposal provenance and human authority before an owner accepts any resulting command. Enforce M00 isolation at startup and deny real adapter routes and credentials. Test outbound denial and environment sentinels before demonstration.

Review lockfile changes, scan dependencies and images in CI, pin actions and image digests after compatibility testing and restrict build credentials. On incident, stop affected simulation workers, preserve scoped redacted evidence, revoke affected sessions or proof and rotate keys, verify data scope, restore a clean isolated copy and record recovery checks. Contact project owners through approved project channels.
