from __future__ import annotations

import hmac
import json
import secrets
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field

from .booking import InMemoryBookingGateway
from .config import Settings, load_settings
from .faq import FAQService
from .intent import IntentRouter
from .models import InboundMessage
from .outbox import RecordingSender, ReliableOutbox
from .security import RateLimiter, secure_identifier, verify_meta_signature
from .service import ConversationService
from .storage import SqliteStore
from .webhook import WebhookFormatError, parse_meta_messages


class SimulatedMessage(BaseModel):
    message_id: str = Field(min_length=1, max_length=128)
    sender_id: str = Field(min_length=1, max_length=128)
    text: str = Field(min_length=1, max_length=4_096)


def build_service(settings: Settings) -> tuple[ConversationService, ReliableOutbox]:
    store = SqliteStore(settings.database_path)
    service = ConversationService(
        store=store,
        router=IntentRouter(settings.handoff_keywords),
        faq=FAQService(settings.business_name),
        bookings=InMemoryBookingGateway(),
        identity_key=settings.api_key or "development-identity-key-do-not-use-in-production",
    )
    return service, ReliableOutbox(RecordingSender())


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or load_settings()
    service, outbox = build_service(config)
    limiter = RateLimiter(config.rate_limit_per_minute)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        yield

    app = FastAPI(
        title="WhatsApp AI Support Agent",
        version="1.0.0",
        docs_url=None if config.is_production else "/docs",
        redoc_url=None,
        lifespan=lifespan,
    )
    app.state.service = service
    app.state.outbox = outbox
    app.state.settings = config

    @app.middleware("http")
    async def security_middleware(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or secrets.token_hex(12)
        length = request.headers.get("content-length")
        if length:
            try:
                if int(length) > config.max_request_bytes:
                    return Response("request too large", status_code=413)
            except ValueError:
                return Response("invalid content length", status_code=400)
        identity = secure_identifier(request.client.host if request.client else "unknown", "rate-limit-key")
        if not limiter.allow(identity):
            return Response("rate limit exceeded", status_code=429)
        response = await call_next(request)
        response.headers.update(
            {
                "X-Request-ID": request_id,
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
                "Referrer-Policy": "no-referrer",
                "Cache-Control": "no-store",
            }
        )
        return response

    def require_api_key(provided: str | None) -> None:
        if config.api_key and (provided is None or not hmac.compare_digest(provided, config.api_key)):
            raise HTTPException(status_code=401, detail="invalid API key")

    @app.get("/health/live")
    def live() -> dict[str, str]:
        return {"status": "alive"}

    @app.get("/health/ready")
    def ready() -> dict[str, str]:
        Path(config.database_path).parent.mkdir(parents=True, exist_ok=True)
        return {"status": "ready"}

    @app.get("/webhooks/meta")
    def verify_webhook(
        mode: str = Query(alias="hub.mode"),
        token: str = Query(alias="hub.verify_token"),
        challenge: str = Query(alias="hub.challenge"),
    ) -> Response:
        if (
            mode != "subscribe"
            or not config.meta_verify_token
            or not hmac.compare_digest(token, config.meta_verify_token)
        ):
            raise HTTPException(status_code=403, detail="webhook verification failed")
        return Response(challenge, media_type="text/plain")

    @app.post("/webhooks/meta", status_code=202)
    async def meta_webhook(
        request: Request, x_hub_signature_256: str | None = Header(default=None)
    ) -> dict[str, int]:
        body = await request.body()
        if not verify_meta_signature(body, x_hub_signature_256, config.meta_app_secret):
            raise HTTPException(status_code=401, detail="invalid webhook signature")
        try:
            payload: dict[str, Any] = json.loads(body)
            messages = parse_meta_messages(payload)
        except (json.JSONDecodeError, WebhookFormatError) as exc:
            raise HTTPException(status_code=400, detail="invalid webhook payload") from exc
        delivered = 0
        for message in messages:
            result = service.process(message)
            if result.response and outbox.deliver(result.response):
                delivered += 1
        return {"accepted": len(messages), "delivered": delivered}

    @app.post("/simulator/messages")
    def simulate(payload: SimulatedMessage, x_api_key: str | None = Header(default=None)) -> dict[str, Any]:
        require_api_key(x_api_key)
        result = service.process(InboundMessage(payload.message_id, payload.sender_id, payload.text))
        if result.response:
            outbox.deliver(result.response)
        return {
            "duplicate": result.duplicate,
            "intent": result.intent.value if result.intent else None,
            "status": result.status.value,
            "response": result.response.text if result.response else None,
        }

    @app.get("/conversations/{sender_id}")
    def conversation(sender_id: str, x_api_key: str | None = Header(default=None)) -> dict[str, Any]:
        require_api_key(x_api_key)
        current = service.store.get_conversation(sender_id)
        return {
            "sender_id": sender_id,
            "status": current.status.value,
            "last_intent": current.last_intent.value if current.last_intent else None,
            "message_count": current.message_count,
            "event_count": service.store.event_count(sender_id),
        }

    return app


app = create_app()
