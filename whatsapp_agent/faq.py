from __future__ import annotations


class FAQService:
    def __init__(self, business_name: str) -> None:
        self.business_name = business_name

    def answer(self, text: str) -> str:
        normalized = text.casefold()
        if "hour" in normalized or "open" in normalized:
            return "Our demo opening hours are Monday to Friday, 9:00 to 17:00."
        if "location" in normalized or "address" in normalized:
            return "This portfolio project uses a fictional business, so no real address is provided."
        if "price" in normalized or "cost" in normalized:
            return "Pricing depends on the requested service. I can collect your needs for a team member."
        if "service" in normalized:
            return "The demo supports enquiries, appointment requests, opt-out and human escalation."
        return f"I can help with {self.business_name} FAQs, appointments, or a human handoff."
