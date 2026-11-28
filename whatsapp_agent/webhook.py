from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from .models import InboundMessage


class WebhookFormatError(ValueError):
    pass


def parse_meta_messages(payload: dict[str, Any]) -> list[InboundMessage]:
    """Parse the documented message shape while safely ignoring status updates."""
    if not isinstance(payload, dict):
        raise WebhookFormatError("webhook payload must be an object")
    messages: list[InboundMessage] = []
    try:
        entries = payload.get("entry", [])
        for entry in entries:
            for change in entry.get("changes", []):
                value = change.get("value", {})
                for item in value.get("messages", []):
                    if item.get("type") != "text":
                        continue
                    text = item.get("text", {}).get("body", "")
                    timestamp = item.get("timestamp")
                    received_at = (
                        datetime.fromtimestamp(int(timestamp), tz=UTC) if timestamp else datetime.now(UTC)
                    )
                    messages.append(
                        InboundMessage(
                            message_id=str(item["id"]),
                            sender_id=str(item["from"]),
                            text=str(text),
                            received_at=received_at,
                            metadata={"channel": "whatsapp_cloud_api"},
                        )
                    )
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise WebhookFormatError("invalid webhook message payload") from exc
    return messages
