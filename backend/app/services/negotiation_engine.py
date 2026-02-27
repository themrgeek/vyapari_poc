"""Rule-based negotiation response engine for the POC.

Scans the user's message for intent keywords and returns an appropriate
counter-response.  Designed to be swapped with an LLM call later.
"""

from __future__ import annotations

import random

_PRICE_KEYWORDS = {"price", "cost", "budget", "expensive", "cheaper", "discount", "rate", "pricing"}
_DELIVERY_KEYWORDS = {"delivery", "shipping", "timeline", "deadline", "lead time", "ship", "deliver"}
_QUANTITY_KEYWORDS = {"quantity", "volume", "units", "bulk", "order size", "moq", "minimum order"}
_QUALITY_KEYWORDS = {"quality", "certif", "iso", "standard", "grade", "specification", "spec"}
_TERMS_KEYWORDS = {"terms", "payment", "contract", "warranty", "guarantee", "net 30", "credit"}

_PRICE_RESPONSES = [
    "We appreciate your interest in competitive pricing. For orders of this scale, we can offer a 12% discount off our standard rates. Would you like a detailed quote?",
    "Our pricing is flexible depending on volume commitments. We could work within your budget if we agree on a 6-month supply contract. What volume are you considering?",
    "We understand cost is important. Let us propose a tiered pricing model — the more you order, the better the unit price. Shall I outline the tiers?",
]

_DELIVERY_RESPONSES = [
    "Our standard lead time is 2-3 weeks for domestic orders. For your first order, we can expedite to 10 business days at no extra charge. Does that work for your timeline?",
    "We have warehouse stock ready for immediate dispatch on most items. Could you share your required delivery schedule so we can confirm availability?",
    "We can accommodate urgent delivery requirements. Our logistics partner offers express shipping with a 5-day guaranteed window. Would you like that option?",
]

_QUANTITY_RESPONSES = [
    "Our minimum order quantity is 500 units, but we're happy to discuss a trial order of 200 units for new partnerships. Would a smaller initial run work for you?",
    "We can be flexible on volumes. For a first order, we can waive the MOQ requirement so you can test quality before committing to larger quantities.",
    "Bulk orders of 1,000+ units receive preferential pricing and priority production slots. What quantity range are you targeting?",
]

_QUALITY_RESPONSES = [
    "All our products are ISO 9001:2015 certified and undergo rigorous quality control. We'd be happy to share our quality documentation and recent audit reports.",
    "Quality is our top priority. We can arrange sample shipments so you can verify our standards firsthand before committing. Shall I send samples?",
    "We maintain strict quality standards with batch-level traceability. We're also open to third-party inspections if that adds confidence to the partnership.",
]

_TERMS_RESPONSES = [
    "For new partners, we typically offer Net-30 payment terms after the first prepaid order. Once the relationship is established, we can extend to Net-60.",
    "We're open to discussing flexible payment terms. A common arrangement is 30% upfront and 70% on delivery. Would that structure work for you?",
    "We can offer a standard 12-month warranty on all products. Payment-wise, we accept letters of credit and bank transfers. What terms would you prefer?",
]

_GENERAL_RESPONSES = [
    "Thank you for your message. We're very interested in exploring this partnership. Could you share more details about your specific requirements so we can tailor our proposal?",
    "That's a great point. Let me discuss this with our team and come back to you with a concrete proposal. In the meantime, is there anything else you'd like to know about our capabilities?",
    "We value transparency in our partnerships. Let's set up a more detailed discussion to align on expectations. What aspects of the deal are most important to you?",
    "Absolutely, we're committed to finding a mutually beneficial arrangement. Could you outline your top three priorities so we can focus our proposal accordingly?",
]

_ACCEPT_RESPONSES = [
    "Wonderful! We're excited to move forward with this partnership. We'll prepare the formal agreement and send it over within 24 hours. Looking forward to working together!",
    "Excellent decision! Let's formalize the terms we've discussed. Our contracts team will draft the agreement shortly. Welcome aboard!",
]

_REJECT_RESPONSES = [
    "We understand this may not be the right fit at this time. If circumstances change, we'd love to revisit the conversation. Thank you for considering us.",
    "We respect your decision. Should your requirements evolve, please don't hesitate to reach out. We wish you the best.",
]


def _lower_has_any(text: str, keywords: set[str]) -> bool:
    lowered = text.lower()
    return any(kw in lowered for kw in keywords)


def generate_response(user_message: str, negotiation_status: str = "negotiating") -> dict:
    """Return {"content": str, "suggested_status": str}."""

    lowered = user_message.lower()

    if any(w in lowered for w in ("accept", "agree", "deal", "let's go", "sounds good", "proceed")):
        return {
            "content": random.choice(_ACCEPT_RESPONSES),
            "suggested_status": "accepted",
        }

    if any(w in lowered for w in ("reject", "decline", "no deal", "not interested", "pass")):
        return {
            "content": random.choice(_REJECT_RESPONSES),
            "suggested_status": "rejected",
        }

    if _lower_has_any(user_message, _PRICE_KEYWORDS):
        return {"content": random.choice(_PRICE_RESPONSES), "suggested_status": negotiation_status}

    if _lower_has_any(user_message, _DELIVERY_KEYWORDS):
        return {"content": random.choice(_DELIVERY_RESPONSES), "suggested_status": negotiation_status}

    if _lower_has_any(user_message, _QUANTITY_KEYWORDS):
        return {"content": random.choice(_QUANTITY_RESPONSES), "suggested_status": negotiation_status}

    if _lower_has_any(user_message, _QUALITY_KEYWORDS):
        return {"content": random.choice(_QUALITY_RESPONSES), "suggested_status": negotiation_status}

    if _lower_has_any(user_message, _TERMS_KEYWORDS):
        return {"content": random.choice(_TERMS_RESPONSES), "suggested_status": negotiation_status}

    return {"content": random.choice(_GENERAL_RESPONSES), "suggested_status": negotiation_status}
