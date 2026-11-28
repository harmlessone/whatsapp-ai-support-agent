# WhatsApp AI Support and Booking Agent

A secure, provider-neutral portfolio project for business enquiries, appointment requests, opt-out and human escalation. It models a WhatsApp Cloud API integration without requiring a Meta, Twilio or WhatsApp account for local development.

This repository uses a fictional clinic and simulated messages. It contains no client conversations, real phone numbers, production credentials or claims of a live customer deployment.

## What it demonstrates

- Meta-style webhook verification and HMAC request-signature validation
- Deterministic intent routing for greetings, FAQs, appointments, human handoff and opt-out
- A two-step appointment-request flow that requires staff confirmation
- Immediate automation pause after human escalation
- Persistent opt-out handling
- Idempotent inbound-message processing
- SQLite conversation state and auditable events
- Provider-independent outbound delivery with retry and dead-letter behavior
- Authenticated local simulator and conversation inspection endpoints
- Rate limiting, body-size limits, request IDs and security headers
- Non-root Docker packaging and an automated CI quality gate

## Architecture

```mermaid
flowchart TD
    A[WhatsApp-style webhook] --> B[Signature and size checks]
    B --> C[Message normalizer]
    C --> D[Conversation service]
    D --> E[Intent router]
    D --> F[SQLite state and audit]
    D --> G[Booking request gateway]
    D --> H[Reliable outbound adapter]
    H --> I[Provider integration boundary]
```

The included sender records messages instead of contacting an external platform. A real provider adapter belongs behind the documented boundary and requires separate credentials, consent review and sandbox testing.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` in development.

Send a simulated message:

```bash
curl -X POST http://127.0.0.1:8000/simulator/messages \
  -H 'Content-Type: application/json' \
  -d '{"message_id":"demo-1","sender_id":"demo-user","text":"I want to book an appointment"}'
```

Set `API_KEY` and include `X-API-Key` when testing authenticated mode.

## Quality checks

The verified local quality gate currently reports 52 passing tests, 98.12% statement coverage, clean Ruff and byte-compilation checks, and no known vulnerabilities in the production dependency set. The Docker build is also required by GitHub Actions because the current local executor does not include a Docker daemon.

```bash
ruff check .
python -m pytest -q --cov=whatsapp_agent --cov-report=term-missing --cov-fail-under=90
python -m compileall -q whatsapp_agent main.py tests
pip-audit -r requirements.txt -s osv
docker build -t whatsapp-ai-agent .
```

## Production boundaries

Before connecting a real WhatsApp Business account:

1. Complete Meta Business and number onboarding outside this repository.
2. Store secrets in a managed secret store and terminate TLS at a trusted edge.
3. Replace the recording sender with an approved provider adapter.
4. Add a real staff queue and explicit ownership for handoffs.
5. Apply an appropriate retention schedule and data-subject request process.
6. Review consent, template-message, opt-out and local privacy requirements.
7. Use a shared rate limiter and managed database for multiple application replicas.

See [Security](SECURITY.md), [Threat model](docs/THREAT_MODEL.md), [Operations](docs/OPERATIONS.md), [Integration boundary](docs/INTEGRATION.md) and [Validation](docs/VALIDATION.md).
