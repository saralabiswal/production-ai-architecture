"""Deterministic intent classification for the support chatbot lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ConversationState, IntentResult, SupportRequest


class IntentClassifier:
    """Classify support messages into bounded workflow intents.

    Purpose: production bots may use a model classifier, but the service should
    still consume a small controlled intent vocabulary.
    """

    def classify(self, request: SupportRequest, state: ConversationState) -> IntentResult:
        """Sequence 06 / Gate 2: classify the support message."""

        text = request.message.lower()

        if any(term in text for term in {"refund exception", "refund override"}):
            return IntentResult("refund_exception", 0.9, ["refund_exception_requested"])
        if "refund" in text:
            return IntentResult("refund_policy", 0.88)
        if any(term in text for term in {"where is my order", "order status", "tracking", "shipment"}):
            return IntentResult("order_status", 0.9)
        if any(term in text for term in {"cancel", "close account"}):
            return IntentResult("account_closure", 0.86, ["account_closure_requested"])
        if any(term in text for term in {"bug", "broken", "not working", "error"}):
            return IntentResult("technical_issue", 0.82)
        if state.last_intent == "order_status" and any(term in text for term in {"yes", "again", "update"}):
            return IntentResult("order_status", 0.72, ["conversation_context_used"])

        return IntentResult("general_question", 0.65, ["low_confidence_default"])
