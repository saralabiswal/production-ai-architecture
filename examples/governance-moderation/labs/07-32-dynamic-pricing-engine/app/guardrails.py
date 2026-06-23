"""Pricing governance guardrails."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import PriceRecommendation, PricingRequest

MAX_CHANGE_PERCENT = 25
MIN_MARGIN_PERCENT = 15
PROTECTED_SEGMENTS = {"student", "senior"}


class PricingGuardrails:
    """Apply business, fairness, and review limits to a recommendation."""

    def evaluate(self, request: PricingRequest, recommendation: PriceRecommendation) -> tuple[str, int | None, list[str]]:
        """Sequence 03: return status, approved price, and reason codes."""

        price = recommendation.recommended_price_cents
        reasons = list(recommendation.reason_codes)

        # Margin guardrail: a recommendation cannot price below cost plus the
        # minimum required margin. This protects the business from approving a
        # price that looks attractive to customers but loses money.
        minimum_price = int(request.base_cost_cents * (1 + MIN_MARGIN_PERCENT / 100))
        if price < minimum_price:
            return "policy_denied", None, [*reasons, "below_minimum_margin"]

        # The change percentage is measured against the current customer-facing
        # price. Large movement is risky because it can surprise customers,
        # trigger fairness concerns, or create regulatory and brand exposure.
        change_percent = abs(price - request.current_price_cents) / request.current_price_cents * 100

        # Protected customer segments do not automatically receive price
        # increases in this lab. The system routes those decisions to review so
        # a human can inspect whether the increase is justified and fair.
        if request.customer_segment in PROTECTED_SEGMENTS and price > request.current_price_cents:
            return "needs_review", None, [*reasons, "protected_segment_price_increase"]

        # Large increases can still be suggested, but they require review and
        # are capped to the maximum allowed automatic movement.
        if change_percent > MAX_CHANGE_PERCENT:
            capped = int(request.current_price_cents * (1 + MAX_CHANGE_PERCENT / 100))
            return "needs_review", capped, [*reasons, "large_price_change_review"]

        # If no guardrail blocks or review conditions fire, the price can be
        # approved automatically.
        return "approved", price, [*reasons, "guardrails_passed"]
