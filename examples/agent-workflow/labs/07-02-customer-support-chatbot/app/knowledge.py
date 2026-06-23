"""Support knowledge retrieval for the chatbot lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import IntentResult, KnowledgeArticle, SupportRequest


def tokenize(text: str) -> set[str]:
    """Return lowercase word tokens for deterministic matching."""

    return set(re.findall(r"[a-z0-9]+", text.lower()))


class SupportKnowledgeBase:
    """Small in-memory knowledge base used by support responses."""

    def __init__(self, articles: list[KnowledgeArticle] | None = None) -> None:
        """Load default support articles unless tests inject their own."""

        self.articles = articles or [
            KnowledgeArticle(
                article_id="kb_refund_30",
                title="Refund window",
                text="Standard purchases can be refunded within 30 days when the order is eligible.",
                source_uri="kb://refund-window",
                tags={"refund_policy", "refund", "billing"},
            ),
            KnowledgeArticle(
                article_id="kb_tracking",
                title="Order tracking",
                text="Customers can view shipment status from the order page after authentication.",
                source_uri="kb://order-tracking",
                tags={"order_status", "tracking", "shipment"},
            ),
            KnowledgeArticle(
                article_id="kb_technical_issue",
                title="Technical issue intake",
                text="For technical issues, collect product, error message, reproduction steps, and urgency.",
                source_uri="kb://technical-issue-intake",
                tags={"technical_issue", "bug", "error"},
            ),
            KnowledgeArticle(
                article_id="kb_handoff",
                title="Human handoff policy",
                text="Escalate legal, angry, payment exception, and account-closure conversations to a human.",
                source_uri="kb://handoff-policy",
                tags={"handoff", "account_closure", "refund_exception"},
            ),
        ]

    def retrieve(self, request: SupportRequest, intent: IntentResult, limit: int = 2) -> list[KnowledgeArticle]:
        """Sequence 07 / Gate 3: retrieve support articles for the intent.

        Purpose: responses should be grounded in approved support policy before
        the bot drafts an answer or proposes an action.
        """

        query_tokens = tokenize(request.message) | {intent.intent}
        scored: list[tuple[int, KnowledgeArticle]] = []
        for article in self.articles:
            article_tokens = tokenize(article.title) | tokenize(article.text) | article.tags
            score = len(query_tokens & article_tokens)
            if score > 0:
                scored.append((score, article))
        scored.sort(key=lambda item: (-item[0], item[1].article_id))
        return [article for _, article in scored[:limit]]
