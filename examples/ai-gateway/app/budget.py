"""Budget and cost helpers for the AI Gateway example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .config import GatewayConfig
from .schemas import GatewayRequest, Route, Usage


class BudgetExceeded(Exception):
    """Typed budget failure converted into a gateway policy denial."""

    def __init__(self, reason_code: str = "budget_exhausted"):
        """Store the machine-readable budget failure reason."""

        super().__init__(reason_code)
        self.reason_code = reason_code


def estimate_tokens(text: str) -> int:
    """Approximate token count for a string.

    Purpose: use a simple deterministic estimate so the example has no tokenizer
    dependency. The rough rule here is one token per four characters.
    """

    # Example:
    #   len("What is Java?") = 13
    #   13 // 4 = 3 estimated tokens
    #
    # `max(1, ...)` ensures even tiny strings count as at least one token.
    return max(1, len(text) // 4)


def estimate_request_tokens(request: GatewayRequest) -> int:
    """Estimate total request budget before the provider call.

    Sequence 11b support: `check_budget` uses this estimate to fail fast before
    a model invocation can spend tenant budget.
    """

    # Estimate prompt/input tokens from both task and content.
    #
    # Example:
    #   task = "summarize"
    #   content = "customer asked about refund"
    #   prompt_tokens = estimate_tokens("summarize\ncustomer asked about refund")
    prompt_tokens = estimate_tokens(request.input.task + "\n" + request.input.content)

    # Add requested output budget because the provider may generate up to this
    # many tokens. This is a preflight estimate before the actual response is
    # known.
    return prompt_tokens + request.options.max_output_tokens


def check_budget(config: GatewayConfig, tenant_id: str, estimated_tokens: int) -> None:
    """Sequence 11b: stop requests that exceed remaining tenant budget."""

    policy = config.tenant_policies.get(tenant_id)
    if policy is None:
        raise BudgetExceeded("unknown_tenant")

    # Example:
    #   remaining_tokens = 100
    #   estimated_tokens = 250
    #   result -> raise "budget_exhausted" before provider call
    if policy.remaining_tokens < estimated_tokens:
        raise BudgetExceeded("budget_exhausted")


def consume_budget(config: GatewayConfig, tenant_id: str, usage: Usage) -> None:
    """Sequence 21d: subtract actual provider usage from tenant budget."""

    policy = config.tenant_policies[tenant_id]

    # Actual usage comes from the provider adapter after generation.
    #
    # Example:
    #   remaining_tokens = 1000
    #   usage.total_tokens = 125
    #   new remaining_tokens = 875
    policy.remaining_tokens = max(0, policy.remaining_tokens - usage.total_tokens)


def estimate_cost(route: Route | None, usage: Usage) -> float:
    """Estimate dollar cost from route pricing and usage.

    Purpose: the response includes cost attribution even in this mock provider
    example, because cost visibility is a core AI gateway responsibility.
    """

    if route is None:
        return 0.0
    # Provider prices are stored per 1,000 tokens, so usage is divided by 1,000.
    #
    # Example:
    #   input_tokens = 500
    #   input_cost_per_1k = 0.001
    #   input_cost = 500 / 1000 * 0.001
    input_cost = usage.input_tokens / 1000 * route.input_cost_per_1k
    output_cost = usage.output_tokens / 1000 * route.output_cost_per_1k
    return round(input_cost + output_cost, 8)
