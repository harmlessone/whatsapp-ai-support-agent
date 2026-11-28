import pytest

from whatsapp_agent.faq import FAQService


@pytest.mark.parametrize(
    "question,phrase",
    [
        ("opening hours", "Monday"),
        ("where is your address", "fictional"),
        ("what is the price", "Pricing"),
        ("which services", "enquiries"),
        ("other", "Demo"),
    ],
)
def test_answers(question, phrase):
    assert phrase in FAQService("Demo Clinic").answer(question)
