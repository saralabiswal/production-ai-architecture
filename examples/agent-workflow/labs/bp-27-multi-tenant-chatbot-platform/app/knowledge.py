"""Tenant-scoped knowledge retrieval."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import ChatRequest, KnowledgeArticle

STOPWORDS = {"a", "an", "and", "for", "how", "i", "the", "to"}


def tokenize(text: str) -> set[str]:
    """Normalize text for deterministic retrieval."""

    return {token for token in re.findall(r"[a-z0-9]+", text.lower()) if token not in STOPWORDS}


class TenantKnowledgeBase:
    """Retrieve only articles owned by the request tenant."""

    def __init__(self) -> None:
        self.articles = [
            KnowledgeArticle(
                "retail_returns",
                "tenant_retail",
                "Retail Returns",
                "Retail customers can return standard orders within 30 days.",
                {"returns", "orders"},
            ),
            KnowledgeArticle(
                "retail_shipping",
                "tenant_retail",
                "Retail Shipping",
                "Express shipping arrives in 2 business days.",
                {"shipping"},
            ),
            KnowledgeArticle(
                "bank_cards",
                "tenant_bank",
                "Bank Card Support",
                "Bank customers can freeze a lost debit card in the mobile app.",
                {"cards", "security"},
            ),
        ]

    def search(self, request: ChatRequest) -> list[KnowledgeArticle]:
        """Sequence 05: retrieve matching articles inside the same tenant only."""

        query = tokenize(request.message)
        matches = []
        for article in self.articles:
            if article.tenant_id != request.tenant_id:
                continue
            terms = tokenize(f"{article.title} {article.body}") | set(article.tags)
            if query & terms:
                matches.append(article)
        return matches
