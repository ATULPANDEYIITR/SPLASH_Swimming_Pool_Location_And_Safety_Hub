# Security and Privacy Notes

## Controls in this branch

- Production startup requires a shared API key of at least 32 characters.
- Configured API keys are compared using `hmac.compare_digest`.
- Request bodies use strict Pydantic schemas with extra fields rejected and bounded strings, coordinates, intervals, and pagination.
- SQL values are passed as bound parameters. Database constraints protect core relationships and session capacity.
- No secrets are read from committed config; `.env` is ignored by Git.
- Docker runs as a non-root user, drops Linux capabilities, disables privilege escalation, and uses a read-only root filesystem in Compose.
- CI includes Bandit and pip-audit steps; the weekly workflow repeats scans.

## Important limitations

The API key is a single shared credential. It does not support human identities, role-based permissions, per-operator tenancy, revocation by user, rate limits, or per-client quotas. Audit actor identity is therefore generic. Do not expose administrative/write APIs to untrusted users.

Audit records are committed separately after domain operations; an outbox or same-transaction audit writer is needed to guarantee atomicity. There is no application-level encryption of the SQLite file or backup. Use encrypted host storage and protect backups.

## Safety data and privacy

Safety/accessibility claims are operator-entered and may be stale or incorrect. Verification flags only reflect recorded application workflow and age. The system cannot certify pool safety, inspect water quality, verify lifeguard presence, or issue emergency alerts.

Reservations intentionally omit personal details and only keep a generated identifier, session reference, and seat count. Do not add children's names, ages, health/medical details, precise location histories, or payment details without a privacy impact assessment, minimisation plan, access controls, retention policy, and legal review.

## Production gate

Before public deployment: complete a threat model, implement operator identity and scoped authorization, rate limiting, secret rotation, request-size limits, atomic audit, encrypted backups with restore tests, retention and incident-response procedures, TLS ingress, and external monitoring. Perform independent dependency/security scans and review findings before launch.
