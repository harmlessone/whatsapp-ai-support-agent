import pytest

from whatsapp_agent.intent import IntentRouter
from whatsapp_agent.models import Intent


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Hello there", Intent.GREETING),
        ("What are your opening hours?", Intent.FAQ),
        ("I need to book an appointment", Intent.BOOKING),
        ("I need a HUMAN please", Intent.HUMAN),
        ("unsubscribe me", Intent.STOP),
        ("something unrelated", Intent.UNKNOWN),
    ],
)
def test_routes_intents(text, expected):
    assert IntentRouter(("human", "agent")).classify(text) == expected


def test_opt_out_takes_precedence():
    assert IntentRouter(("agent",)).classify("agent stop") == Intent.STOP
