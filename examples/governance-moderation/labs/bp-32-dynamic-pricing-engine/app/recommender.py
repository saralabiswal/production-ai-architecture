"""Deterministic price recommendation model."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import PriceRecommendation, PricingRequest


class PricingRecommender:
    """Recommend price from cost, demand, inventory, and competitor signal."""

    def recommend(self, request: PricingRequest) -> PriceRecommendation:
        """Sequence 02: produce raw price before governance guardrails."""

        # Start with the price the business is currently charging. This makes
        # every recommendation explainable as a delta from a known baseline.
        price = request.current_price_cents
        reasons = []

        # A demand index above 1.0 means demand is stronger than normal. The
        # lab uses 1.2 as the threshold where the pricing model may increase
        # price. A production model would usually learn this from sales,
        # conversion, seasonality, and elasticity data.
        if request.demand_index > 1.2:
            price = int(price * 1.15)
            reasons.append("demand_increase")

        # Low inventory is another signal that the item can tolerate a higher
        # price or should be protected from selling out too quickly.
        if request.inventory_units < 10:
            price = int(price * 1.10)
            reasons.append("low_inventory")

        # Competitor price acts as a market-pressure signal. If our computed
        # price is above the competitor, this simple model moves halfway toward
        # the competitor instead of blindly overpricing the product.
        if request.competitor_price_cents < price:
            price = int((price + request.competitor_price_cents) / 2)
            reasons.append("competitor_adjustment")

        # Reason codes are as important as the number. They explain why the
        # recommendation changed and feed the guardrail, review, and audit path.
        return PriceRecommendation(price, reasons or ["price_unchanged"])
