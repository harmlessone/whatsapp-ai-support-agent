# Operations Guide

## Health

- `GET /health/live` confirms that the process is responsive.
- `GET /health/ready` confirms that the local data directory can be prepared.

## Monitoring signals

- webhook signature failures
- HTTP 401, 413 and 429 rates
- dead-letter count and oldest undelivered message
- handoff queue age
- database capacity, latency and backup freshness

Never put message bodies, access tokens or full phone numbers in logs or metrics.

## Backup and recovery

Stop writes or use a SQLite-aware snapshot procedure. Encrypt backups, test restoration and restrict access. A horizontally scaled deployment should replace SQLite and the in-memory outbox/rate limiter with managed shared services.

## Incident response

1. Disable the provider webhook or rotate the compromised secret.
2. Preserve minimal audit evidence without copying conversation content unnecessarily.
3. Identify affected identifiers and time ranges.
4. Restore delivery only after signature, access and opt-out controls are verified.
5. Follow applicable notification and data-handling obligations.
