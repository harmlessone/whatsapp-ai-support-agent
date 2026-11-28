import pytest

from whatsapp_agent.webhook import WebhookFormatError, parse_meta_messages


def payload(message_type="text"):
    return {
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "messages": [
                                {
                                    "id": "wamid.1",
                                    "from": "234",
                                    "timestamp": "1795860000",
                                    "type": message_type,
                                    "text": {"body": "hello"},
                                }
                            ]
                        }
                    }
                ]
            }
        ]
    }


def test_parses_text_message():
    messages = parse_meta_messages(payload())
    assert len(messages) == 1
    assert messages[0].message_id == "wamid.1"
    assert messages[0].text == "hello"


def test_ignores_status_and_non_text_updates():
    assert parse_meta_messages({"entry": [{"changes": [{"value": {"statuses": []}}]}]}) == []
    assert parse_meta_messages(payload("image")) == []


def test_rejects_malformed_message():
    malformed = {"entry": [{"changes": [{"value": {"messages": [{"type": "text"}]}}]}]}
    with pytest.raises(WebhookFormatError):
        parse_meta_messages(malformed)


def test_rejects_non_object_payload():
    with pytest.raises(WebhookFormatError, match="object"):
        parse_meta_messages([])
