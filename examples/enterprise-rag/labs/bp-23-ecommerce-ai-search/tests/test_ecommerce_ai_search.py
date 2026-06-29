# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import SearchRequest
from app.service import EcommerceSearchService


def request(
    *,
    key: str,
    query: str = "portable python laptop",
    preferences: set[str] | None = None,
    category: str | None = None,
):
    return SearchRequest(
        request_id=f"req_{key}",
        tenant_id="shop_demo",
        query=query,
        user_preferences=preferences or set(),
        category_filter=category,
        idempotency_key=key,
    )


class EcommerceAiSearchTests(unittest.TestCase):
    def test_retrieves_in_stock_product(self):
        service = EcommerceSearchService()

        result = service.search(request(key="k1"))

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.product_ids[0], "p_laptop_1")
        self.assertIn("Lightweight Python Developer Laptop", result.answer)

    def test_out_of_stock_products_are_excluded(self):
        service = EcommerceSearchService()

        result = service.search(request(key="k1", query="gaming graphics laptop"))

        self.assertEqual(result.status, "completed")
        self.assertNotIn("p_laptop_2", result.product_ids)
        self.assertIn("p_laptop_1", result.product_ids)

    def test_user_preference_boosts_relevant_product(self):
        service = EcommerceSearchService()

        result = service.search(request(key="k1", query="quiet coding gear", preferences={"developer"}))

        self.assertEqual(result.product_ids[0], "p_keyboard_1")
        self.assertIn("preference:developer", result.reason_codes)

    def test_category_filter_limits_results(self):
        service = EcommerceSearchService()

        result = service.search(request(key="k1", query="wireless battery", category="audio"))

        self.assertEqual(result.product_ids, ["p_headphones_1"])

    def test_blocked_search_intent_is_denied(self):
        service = EcommerceSearchService()

        result = service.search(request(key="k1", query="counterfeit laptop"))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["blocked_search_intent"])

    def test_no_results_returns_grounded_empty_answer(self):
        service = EcommerceSearchService()

        result = service.search(request(key="k1", query="espresso machine"))

        self.assertEqual(result.status, "no_results")
        self.assertEqual(result.product_ids, [])
        self.assertIn("No in-stock products matched", result.answer)

    def test_idempotency_replays_without_duplicate_audit(self):
        service = EcommerceSearchService()

        first = service.search(request(key="same"))
        second = service.search(request(key="same"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.product_ids, first.product_ids)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
