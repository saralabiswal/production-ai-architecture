"""Deterministic email intent classifier."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import EmailMessage, IntentResult


class EmailIntentClassifier:
    """Classify one email into a bounded set of assistant intents."""

    def classify(self, message: EmailMessage) -> IntentResult:
        """Sequence 06: infer intent from subject and body.

        Purpose: production systems may use a model here, but the rest of the
        assistant should only see a stable intent contract.
        """

        text = f"{message.subject} {message.body}".lower()
        if any(term in text for term in ["wire transfer", "legal notice", "subpoena"]):
            return IntentResult("sensitive_request", 0.95, ["sensitive_or_regulated"])
        if any(term in text for term in ["meet", "calendar", "available", "schedule"]):
            return IntentResult("meeting_request", 0.88, ["meeting_terms"])
        if any(term in text for term in ["invoice", "payment", "receipt"]):
            return IntentResult("finance_review", 0.86, ["finance_terms"])
        if any(term in text for term in ["unsubscribe", "marketing"]):
            return IntentResult("low_value", 0.82, ["marketing_terms"])
        if "?" in message.body or any(term in text for term in ["help", "question", "status"]):
            return IntentResult("customer_question", 0.84, ["question_terms"])
        return IntentResult("general_reply", 0.72, ["default_intent"])
