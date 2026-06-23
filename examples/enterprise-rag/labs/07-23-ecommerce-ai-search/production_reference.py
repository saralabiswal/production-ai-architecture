"""Production reference sketch for e-commerce AI search."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from typing import Protocol


class ProductSearchIndex(Protocol):
    def search(self, query: str, filters: dict, limit: int) -> list[dict]:
        """Return lexical/vector product candidates with evidence fields."""


class InventoryService(Protocol):
    def available(self, product_ids: list[str], region: str) -> dict[str, bool]:
        """Return current availability by product and fulfillment region."""


class RankingService(Protocol):
    def rank(self, candidates: list[dict], user_context: dict, business_rules: dict) -> list[dict]:
        """Rank products using relevance, personalization, and governed business rules."""


class AnswerGenerator(Protocol):
    def compose(self, query: str, products: list[dict]) -> str:
        """Generate a grounded answer from selected product evidence only."""


class SearchAuditSink(Protocol):
    def write(self, event: dict) -> None:
        """Persist query, filters, product IDs, ranking reasons, and answer trace."""


# Production path:
# 1. Validate search intent and filters.
# 2. Retrieve product candidates from hybrid search.
# 3. Join inventory, pricing, and promotions.
# 4. Rank with relevance, personalization, and business constraints.
# 5. Compose grounded answer from selected products.
# 6. Emit metrics and audit evidence.
