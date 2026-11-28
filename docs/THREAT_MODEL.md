# Threat Model

| Risk | Included control | Remaining deployment work |
|---|---|---|
| Forged webhook | HMAC validation over the raw body | Rotate secrets and monitor failures |
| Replay or duplicate delivery | Unique provider message ID | Define provider-specific replay window |
| Endpoint abuse | Rate and body-size limits | Use a shared edge limiter for replicas |
| Unauthorized inspection | Optional API key | Add identity-aware access and roles |
| Personal-data leakage | No message-body logging; synthetic fixtures | Retention, encryption and access reviews |
| Automation after opt-out | Persistent opted-out state | Synchronize suppression across campaigns |
| Automation during escalation | Handed-off state pauses normal flows | Connect an owned staff queue and SLA |
| Provider outage | Bounded retry and dead-letter list | Durable queue, alerting and replay tooling |
| Prompt injection | Reference router executes no tools or external content | Constrain any future LLM and tool permissions |

The reference implementation intentionally avoids autonomous external actions, payments, medical advice and confirmed calendar booking.
