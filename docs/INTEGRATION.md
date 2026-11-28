# Provider Integration Boundary

The domain service does not depend on Meta or Twilio SDKs. `parse_meta_messages` is the inbound adapter, and `MessageSender` is the outbound port.

For a real deployment, implement a sender that:

- uses an approved WhatsApp Business provider and sandbox first
- reads credentials from a secret manager
- applies provider timeouts and interprets retryable status codes
- never retries permanent consent or template errors
- records provider message IDs for reconciliation
- preserves correlation IDs without logging message bodies
- places exhausted deliveries in a durable dead-letter queue

The included appointment gateway records a request. It does not claim calendar availability or create a confirmed appointment. A calendar/CRM adapter must preserve that distinction and handle conflicts idempotently.
