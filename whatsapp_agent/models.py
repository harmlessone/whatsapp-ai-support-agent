from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any


def utc_now() -> datetime:
    return datetime.now(UTC)


class Intent(StrEnum):
    GREETING = "greeting"
    FAQ = "faq"
    BOOKING = "booking"
    HUMAN = "human_handoff"
    STOP = "stop"
    UNKNOWN = "unknown"


class ConversationStatus(StrEnum):
    ACTIVE = "active"
    AWAITING_BOOKING_DETAILS = "awaiting_booking_details"
    HANDED_OFF = "handed_off"
    OPTED_OUT = "opted_out"


@dataclass(frozen=True, slots=True)
class InboundMessage:
    message_id: str
    sender_id: str
    text: str
    received_at: datetime = field(default_factory=utc_now)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.message_id.strip():
            raise ValueError("message_id is required")
        if not self.sender_id.strip():
            raise ValueError("sender_id is required")
        if not self.text.strip():
            raise ValueError("text is required")
        if len(self.text) > 4_096:
            raise ValueError("text exceeds 4096 characters")
        if self.received_at.tzinfo is None:
            raise ValueError("received_at must be timezone-aware")


@dataclass(frozen=True, slots=True)
class OutboundMessage:
    recipient_id: str
    text: str
    correlation_id: str


@dataclass(slots=True)
class Conversation:
    sender_id: str
    status: ConversationStatus = ConversationStatus.ACTIVE
    last_intent: Intent | None = None
    message_count: int = 0
    updated_at: datetime = field(default_factory=utc_now)


@dataclass(frozen=True, slots=True)
class AppointmentRequest:
    sender_id: str
    requested_time: str
    notes: str = ""


@dataclass(frozen=True, slots=True)
class ProcessingResult:
    duplicate: bool
    intent: Intent | None
    response: OutboundMessage | None
    status: ConversationStatus
