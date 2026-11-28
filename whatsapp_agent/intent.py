from __future__ import annotations

import re

from .models import Intent


class IntentRouter:
    """Transparent reference router; replaceable by an approved AI provider."""

    def __init__(self, handoff_keywords: tuple[str, ...]) -> None:
        self._handoff = tuple(keyword.casefold() for keyword in handoff_keywords)

    def classify(self, text: str) -> Intent:
        normalized = re.sub(r"\s+", " ", text.strip().casefold())
        words = set(re.findall(r"[a-z']+", normalized))
        if words & {"stop", "unsubscribe", "cancel", "end"}:
            return Intent.STOP
        if any(keyword in normalized for keyword in self._handoff):
            return Intent.HUMAN
        if words & {"book", "booking", "appointment", "schedule", "reschedule"}:
            return Intent.BOOKING
        if words & {"hi", "hello", "hey", "morning", "afternoon", "evening"}:
            return Intent.GREETING
        if words & {"price", "cost", "hours", "open", "location", "address", "services"}:
            return Intent.FAQ
        return Intent.UNKNOWN
