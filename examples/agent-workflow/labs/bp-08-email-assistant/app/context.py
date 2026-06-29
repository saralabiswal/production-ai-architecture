"""Context retrieval for drafting email replies."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ContextSnippet, EmailMessage, IntentResult


class EmailContextStore:
    """Return small, safe snippets for deterministic drafting.

    Purpose: email assistants often need account, calendar, policy, or style
    context. This boundary keeps retrieval separate from the drafting step.
    """

    def retrieve(self, message: EmailMessage, intent: IntentResult) -> list[ContextSnippet]:
        """Sequence 07: retrieve context based on classified intent."""

        if intent.intent == "meeting_request":
            return [
                ContextSnippet("calendar_policy", "Offer two time windows and create a tentative hold only."),
                ContextSnippet("signature", "Regards, Product Team"),
            ]
        if intent.intent == "finance_review":
            return [
                ContextSnippet("finance_policy", "Invoices must be reviewed by Finance before payment."),
                ContextSnippet("signature", "Regards, Product Team"),
            ]
        if intent.intent == "customer_question":
            return [
                ContextSnippet("support_policy", "Acknowledge the request and ask for one missing detail if needed."),
                ContextSnippet("signature", "Regards, Product Team"),
            ]
        return [ContextSnippet("signature", "Regards, Product Team")]
