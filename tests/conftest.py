from __future__ import annotations

import pytest

from whatsapp_agent.booking import InMemoryBookingGateway
from whatsapp_agent.faq import FAQService
from whatsapp_agent.intent import IntentRouter
from whatsapp_agent.service import ConversationService
from whatsapp_agent.storage import SqliteStore


@pytest.fixture
def store(tmp_path):
    return SqliteStore(str(tmp_path / "test.db"))


@pytest.fixture
def bookings():
    return InMemoryBookingGateway()


@pytest.fixture
def service(store, bookings):
    return ConversationService(
        store,
        IntentRouter(("human", "agent", "urgent")),
        FAQService("Demo Clinic"),
        bookings,
        "test-identity-key",
    )
