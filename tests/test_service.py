from whatsapp_agent.models import ConversationStatus, InboundMessage, Intent


def send(service, number, text, message_id):
    return service.process(InboundMessage(message_id, number, text))


def test_greeting(service):
    result = send(service, "234", "hello", "m1")
    assert result.intent == Intent.GREETING
    assert "appointment" in result.response.text


def test_booking_flow(service, bookings):
    first = send(service, "234", "book appointment", "m1")
    assert first.status == ConversationStatus.AWAITING_BOOKING_DETAILS
    second = send(service, "234", "Friday at 10", "m2")
    assert second.status == ConversationStatus.ACTIVE
    assert "REQ-0001" in second.response.text
    assert bookings.requests[0].requested_time == "Friday at 10"


def test_handoff_pauses_automation(service):
    first = send(service, "234", "human", "m1")
    assert first.status == ConversationStatus.HANDED_OFF
    second = send(service, "234", "hello again", "m2")
    assert "already waiting" in second.response.text


def test_opt_out_is_respected(service):
    first = send(service, "234", "stop", "m1")
    assert first.status == ConversationStatus.OPTED_OUT
    second = send(service, "234", "hello", "m2")
    assert second.response is None
    assert second.status == ConversationStatus.OPTED_OUT


def test_duplicate_has_no_second_response(service):
    send(service, "234", "hello", "m1")
    duplicate = send(service, "234", "hello", "m1")
    assert duplicate.duplicate
    assert duplicate.response is None


def test_unknown_fails_safely(service):
    assert "did not understand" in send(service, "234", "xyz", "m1").response.text
