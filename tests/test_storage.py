from whatsapp_agent.models import Conversation, ConversationStatus, Intent


def test_claim_is_idempotent(store):
    assert store.claim_message("m1", "hash")
    assert not store.claim_message("m1", "hash")


def test_conversation_round_trip(store):
    conversation = Conversation("234", ConversationStatus.HANDED_OFF, Intent.HUMAN, 2)
    store.save_conversation(conversation)
    loaded = store.get_conversation("234")
    assert loaded.status == ConversationStatus.HANDED_OFF
    assert loaded.last_intent == Intent.HUMAN
    assert loaded.message_count == 2


def test_event_count(store):
    store.append_event("234", "test", {"safe": True})
    assert store.event_count("234") == 1


def test_missing_conversation_is_active(store):
    assert store.get_conversation("new").status == ConversationStatus.ACTIVE
