# Security test specifications

**DRAFT — PENDING ARCHITECTURE APPROVAL**

All cases **NOT EXECUTED**. Synthetic fixtures only.

| Test | Requirement | Expected outcome |
|---|---|---|
| SEC-TC-001 | FR-M01-006 | Reject invalid CSRF and expired session or proof without disclosure |
| SEC-TC-002 | FR-M01-004 | Reject unauthorized mutation and stale version without state change |
| SEC-TC-003 | FR-M02-002 | Attribute review and deduplicate replay without changing audit history |
| SEC-TC-004 | FR-M02-006 | Deny cross-tenant indirect reads and omit private markers from logs and caches |
| SEC-TC-005 | FR-M03-008 | Reject oversized or malformed attachments and rate-limit excess work |
| SEC-TC-006 | FR-M01-004 | Deny self elevation, suspended membership and arbitrary intake tenant |
| SEC-TC-007 | FR-M00-009 | Abort wrong database and real adapter activation with zero external attempts |
| SEC-TC-008 | FR-M00-006 | Reject unreviewed dependency lock drift in CI gate |
| SEC-TC-009 | FR-M06-005 | Accepting suggestion changes no authoritative state |
| SEC-TC-010 | FR-M05-007 | Lost response is recoverable with retained proof, lost proof fails closed and expired session pauses queue until same scope authenticates |

For every permission row generate allow and deny test variants, including inactive actor and wrong tenant where applicable. Verify expected HTTP status, sanitized responses and no unauthorized database effects.

Extend API-TC-064/089/090 and DB-TC-073 with wrong organization, unauthorized issuer, duplicate active grant and immediate revocation denial. Exercise missing grant, inactive membership, incorrect role and wrong recipient separately in API-TC-070. API-TC-073 also denies stale version and undelivered or wrong-recipient acknowledgement. All NOT EXECUTED.
