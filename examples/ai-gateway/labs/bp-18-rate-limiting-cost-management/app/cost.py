"""Token estimation and cost calculation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import math
import re

from .schemas import CostEstimate, TenantPlan, UsageRequest


def estimate_input_tokens(prompt: str) -> int:
    """Estimate prompt tokens with a deterministic word/punctuation counter."""

    return max(1, len(re.findall(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]", prompt)))


def estimate_cost(request: UsageRequest, plan: TenantPlan) -> CostEstimate:
    """Sequence 04: estimate request cost before any provider call.

    Real gateways usually use tokenizer libraries for each model. This lab uses
    a stable approximation so readers can follow the cost gate in tests.
    """

    input_tokens = estimate_input_tokens(request.prompt)
    output_tokens = max(1, request.max_output_tokens)
    total_tokens = input_tokens + output_tokens
    price = plan.model_price_per_1k_tokens_cents.get(request.model)
    if price is None:
        return CostEstimate(input_tokens, output_tokens, total_tokens, 0)
    multiplier = plan.priority_multipliers.get(request.priority, 1.0)
    estimated = math.ceil((total_tokens / 1000) * price * multiplier)
    return CostEstimate(input_tokens, output_tokens, total_tokens, max(1, estimated))
