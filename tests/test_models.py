from datetime import datetime

import pytest

from whatsapp_agent.models import InboundMessage


@pytest.mark.parametrize("kwargs", [{"message_id": ""}, {"sender_id": ""}, {"text": ""}])
def test_message_requires_fields(kwargs):
    values = {"message_id": "m1", "sender_id": "234", "text": "hello"} | kwargs
    with pytest.raises(ValueError):
        InboundMessage(**values)


def test_message_rejects_long_text():
    with pytest.raises(ValueError, match="4096"):
        InboundMessage("m1", "234", "x" * 4097)


def test_message_requires_timezone():
    with pytest.raises(ValueError, match="timezone"):
        InboundMessage("m1", "234", "hello", datetime(2026, 1, 1))
