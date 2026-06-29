"""Latency and cost budget helpers for the Latency Quality Router example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass

from .schemas import LatencyQualityRequest, RouteProfile


@dataclass(frozen=True)
class ExecutionDepth:
    """Adjusted quality work after applying latency budget constraints."""

    retrieval_top_k: int
    rerank_top_k: int
    validation_level: str
    model_route_override: str | None
    async_required: bool
    reason_codes: list[str]


class LatencyBudgetExceeded(Exception):
    """Raised when the request cannot be served or degraded within budget."""

    def __init__(self, reason_code: str) -> None:
        super().__init__(reason_code)
        self.reason_code = reason_code


def estimate_tokens(text: str) -> int:
    """Estimate token count with a deterministic word-count approximation."""

    return max(1, len(text.split()))


def estimate_cost_usd(input_tokens: int, output_tokens: int, cost_per_1k_tokens: float) -> float:
    """Estimate request cost for budget checks and response metadata."""

    return round(((input_tokens + output_tokens) / 1000) * cost_per_1k_tokens, 6)


def allocate_execution_depth(request: LatencyQualityRequest, profile: RouteProfile) -> ExecutionDepth:
    """Sequence 11-12 / Gate 3: choose how much quality work fits in budget.

    Example:
    - grounded answer with 6000 ms: retrieval and reranking stay enabled
    - grounded answer with 800 ms: optional retrieval/reranking are skipped
      and the route degrades to a small model when `allow_degraded=true`
    """

    budget_ms = request.constraints.latency_budget_ms
    if budget_ms >= profile.p95_target_ms:
        return ExecutionDepth(
            retrieval_top_k=profile.retrieval_top_k,
            rerank_top_k=profile.rerank_top_k,
            validation_level=profile.validation_level,
            model_route_override=None,
            async_required=False,
            reason_codes=["full_quality_budget_available"],
        )

    if budget_ms >= profile.min_sync_budget_ms:
        reason_codes = ["below_p95_budget"]
        rerank_top_k = 0 if profile.rerank_top_k else 0
        if profile.rerank_top_k:
            reason_codes.append("rerank_skipped_latency_budget")
        return ExecutionDepth(
            retrieval_top_k=profile.retrieval_top_k,
            rerank_top_k=rerank_top_k,
            validation_level=profile.validation_level,
            model_route_override=None,
            async_required=False,
            reason_codes=reason_codes,
        )

    if profile.fallback_mode == "async":
        return ExecutionDepth(
            retrieval_top_k=0,
            rerank_top_k=0,
            validation_level="queued_for_async_quality",
            model_route_override=None,
            async_required=True,
            reason_codes=["async_required_latency_budget"],
        )

    if request.constraints.allow_degraded:
        return ExecutionDepth(
            retrieval_top_k=0,
            rerank_top_k=0,
            validation_level="schema_only",
            model_route_override="fast-small",
            async_required=False,
            reason_codes=["retrieval_skipped_latency_budget", "degraded_fast_route"],
        )

    raise LatencyBudgetExceeded("latency_budget_too_small")
