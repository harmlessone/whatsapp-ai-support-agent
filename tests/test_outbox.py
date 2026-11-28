from whatsapp_agent.models import OutboundMessage
from whatsapp_agent.outbox import MessageSender, RecordingSender, ReliableOutbox


class FailingSender(MessageSender):
    def __init__(self):
        self.calls = 0

    def send(self, message):
        self.calls += 1
        raise RuntimeError("provider unavailable")


def test_successful_delivery():
    sender = RecordingSender()
    outbox = ReliableOutbox(sender)
    message = OutboundMessage("234", "hello", "m1")
    assert outbox.deliver(message)
    assert sender.sent == [message]


def test_failed_delivery_is_dead_lettered():
    sender = FailingSender()
    outbox = ReliableOutbox(sender, max_attempts=2)
    message = OutboundMessage("234", "hello", "m1")
    assert not outbox.deliver(message)
    assert sender.calls == 2
    assert outbox.dead_letters == [message]
