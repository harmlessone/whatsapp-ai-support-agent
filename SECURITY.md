# Security Policy

## Supported version

Security fixes are applied to the current `main` branch.

## Reporting

Do not open a public issue containing credentials, personal data or exploitable details. Contact the repository owner privately and include reproduction steps, impact and the affected commit.

## Implemented controls

- HMAC-SHA256 validation for provider webhook bodies
- Constant-time comparisons for secrets
- Production startup failure when required secrets are missing or weak
- Authenticated simulator and inspection endpoints
- Request-size and rate limits
- Idempotent inbound-message processing
- Opt-out persistence and automation pause on handoff
- Pseudonymous identifiers for message claims
- Non-root, read-only container deployment
- Dependency audit in CI

## Deployment responsibility

The example is not a hosted service. Operators must provide TLS, secret management, access logs without message bodies, database backups, monitoring, retention rules, incident response and jurisdiction-appropriate privacy controls.
