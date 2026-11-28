# Validation Evidence

The automated suite checks:

- model and configuration validation
- production secret requirements
- intent precedence and routing
- FAQ responses
- message idempotency and SQLite state recovery
- HMAC verification, pseudonymization, redaction and rate limiting
- webhook normalization and malformed payload rejection
- appointment-request, human-handoff and opt-out flows
- outbound retries and dead-letter behavior
- API authentication, validation, security headers and body-size enforcement

CI also runs linting, byte-compilation, dependency auditing and a Docker build.

## Current verified result

- 52 automated tests passed
- 98.12% statement coverage
- Ruff lint and formatting checks passed
- Python byte-compilation passed
- the production dependency audit reported no known vulnerabilities

The Docker build is defined as a required GitHub Actions step. It is not claimed as locally verified because the local executor does not provide a Docker daemon.

## Evidence limits

Tests use synthetic identifiers and a fictional clinic. They do not establish WhatsApp Business approval, real delivery, production availability, privacy compliance, booking conversion or customer results. Those claims require evidence from an authorized deployment.
