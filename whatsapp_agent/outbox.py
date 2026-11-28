from __future__ import annotations

from dataclasses import dataclass, field

from .models import OutboundMessage


class MessageSender:
    def send(self, message: OutboundMessage) -> None:
        raise NotImplementedError


@dataclass(slots=True)
class RecordingSender(MessageSender):
    sent: list[OutboundMessage] = field(default_factory=list)

    def send(self, message: OutboundMessage) -> None:
        self.sent.append(message)


class ReliableOutbox:
    def __init__(self, sender: MessageSender, max_attempts: int = 3) -> None:
        self.sender = sender
        self.max_attempts = max_attempts
        self.dead_letters: list[OutboundMessage] = []

    def deliver(self, message: OutboundMessage) -> bool:
        for _ in range(self.max_attempts):
            try:
                self.sender.send(message)
                return True
            except Exception:  # Boundary retries provider failures; failure is recorded below.
                continue
        self.dead_letters.append(message)
        return False
