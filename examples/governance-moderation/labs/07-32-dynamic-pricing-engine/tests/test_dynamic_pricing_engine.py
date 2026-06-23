# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import PricingRequest
from app.service import DynamicPricingService


def request(
    *,
    key: str,
    current: int = 10000,
    cost: int = 6000,
    demand: float = 1.0,
    inventory: int = 50,
    competitor: int = 11000,
    segment: str = "standard",
):
    return PricingRequest(
        request_id=f"req_{key}",
        tenant_id="tenant_demo",
        product_id="sku_1",
        current_price_cents=current,
        base_cost_cents=cost,
        demand_index=demand,
        inventory_units=inventory,
        competitor_price_cents=competitor,
        customer_segment=segment,
        idempotency_key=key,
    )


class DynamicPricingEngineTests(unittest.TestCase):
    def test_price_approved_when_guardrails_pass(self):
        service = DynamicPricingService()

        result = service.price(request(key="k1", demand=1.3))

        self.assertEqual(result.status, "approved")
        self.assertGreater(result.approved_price_cents, 10000)
        self.assertIn("guardrails_passed", result.reason_codes)

    def test_below_margin_is_denied(self):
        service = DynamicPricingService()

        result = service.price(request(key="k1", current=10000, cost=9500, competitor=8000))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.approved_price_cents, None)
        self.assertIn("below_minimum_margin", result.reason_codes)

    def test_protected_segment_increase_routes_to_review(self):
        service = DynamicPricingService()

        result = service.price(request(key="k1", demand=1.3, segment="student"))

        self.assertEqual(result.status, "needs_review")
        self.assertEqual(result.review_id, "review_1")
        self.assertIn("protected_segment_price_increase", result.reason_codes)

    def test_large_change_routes_to_review_with_capped_price(self):
        service = DynamicPricingService()

        result = service.price(request(key="k1", demand=2.0, inventory=1, competitor=50000))

        self.assertEqual(result.status, "needs_review")
        self.assertEqual(result.approved_price_cents, 12500)
        self.assertIn("large_price_change_review", result.reason_codes)

    def test_competitor_adjustment_can_reduce_recommendation(self):
        service = DynamicPricingService()

        result = service.price(request(key="k1", demand=1.3, competitor=9000))

        self.assertEqual(result.status, "approved")
        self.assertLess(result.approved_price_cents, 11500)
        self.assertIn("competitor_adjustment", result.reason_codes)

    def test_low_inventory_increases_price(self):
        service = DynamicPricingService()

        result = service.price(request(key="k1", inventory=2))

        self.assertEqual(result.status, "approved")
        self.assertIn("low_inventory", result.reason_codes)

    def test_idempotency_replays_without_duplicate_review_or_audit(self):
        service = DynamicPricingService()

        first = service.price(request(key="same", demand=1.3, segment="student"))
        second = service.price(request(key="same", demand=1.3, segment="student"))

        self.assertTrue(second.replayed)
        self.assertEqual(second.review_id, first.review_id)
        self.assertEqual(len(service.review.packets), 1)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
