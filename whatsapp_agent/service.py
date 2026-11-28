from __future__ import annotations

from .booking import BookingGateway
from .faq import FAQService
from .intent import IntentRouter
from .models import (
    AppointmentRequest,
    ConversationStatus,
    InboundMessage,
    Intent,
    OutboundMessage,
    ProcessingResult,
    utc_now,
)
from .security import secure_identifier
from .storage import SqliteStore


class ConversationService:
    def __init__(
        self,
        store: SqliteStore,
        router: IntentRouter,
        faq: FAQService,
        bookings: BookingGateway,
        identity_key: str,
    ) -> None:
        self.store = store
        self.router = router
        self.faq = faq
        self.bookings = bookings
        self.identity_key = identity_key

    def process(self, message: InboundMessage) -> ProcessingResult:
        sender_hash = secure_identifier(message.sender_id, self.identity_key)
        conversation = self.store.get_conversation(message.sender_id)
        if not self.store.claim_message(message.message_id, sender_hash):
            return ProcessingResult(True, None, None, conversation.status)

        if conversation.status == ConversationStatus.OPTED_OUT:
            self.store.append_event(message.sender_id, "ignored_after_opt_out", {})
            return ProcessingResult(False, None, None, conversation.status)

        intent = self.router.classify(message.text)
        response_text: str
        if intent == Intent.STOP:
            conversation.status = ConversationStatus.OPTED_OUT
            response_text = "You have been opted out. No further automated messages will be sent."
        elif intent == Intent.HUMAN:
            conversation.status = ConversationStatus.HANDED_OFF
            response_text = "I have paused automation and flagged this conversation for a human team member."
        elif conversation.status == ConversationStatus.HANDED_OFF:
            response_text = "Your conversation is already waiting for a human team member."
        elif conversation.status == ConversationStatus.AWAITING_BOOKING_DETAILS:
            reference = self.bookings.request(
                AppointmentRequest(message.sender_id, message.text, "Requested through chat")
            )
            conversation.status = ConversationStatus.ACTIVE
            intent = Intent.BOOKING
            response_text = (
                f"Thanks. Your appointment request {reference} has been recorded for staff confirmation."
            )
        elif intent == Intent.BOOKING:
            conversation.status = ConversationStatus.AWAITING_BOOKING_DETAILS
            response_text = "What date and time would you prefer? A team member will confirm availability."
        elif intent == Intent.GREETING:
            response_text = (
                "Hello. I can answer common questions, take an appointment request, "
                "or connect you to a person."
            )
        elif intent == Intent.FAQ:
            response_text = self.faq.answer(message.text)
        else:
            response_text = (
                "I did not understand that safely. Please ask about services or appointments, "
                "or type 'human'."
            )

        conversation.last_intent = intent
        conversation.message_count += 1
        conversation.updated_at = utc_now()
        self.store.save_conversation(conversation)
        self.store.append_event(
            message.sender_id,
            "message_processed",
            {"message_id": message.message_id, "intent": intent.value, "status": conversation.status.value},
        )
        response = OutboundMessage(message.sender_id, response_text, message.message_id)
        return ProcessingResult(False, intent, response, conversation.status)
