"""Capacity planning calculations."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import math

from .schemas import CapacityPlan, CapacityPool, WorkloadForecast


def required_tokens_per_minute(forecast: WorkloadForecast, headroom_percent: int) -> int:
    """Sequence 03: convert request forecast into peak token demand."""

    average_tokens = forecast.average_input_tokens + forecast.average_output_tokens
    peak_tokens = forecast.requests_per_minute * average_tokens * forecast.peak_multiplier
    return math.ceil(peak_tokens * (1 + headroom_percent / 100))


def required_concurrency(forecast: WorkloadForecast) -> int:
    """Sequence 04: estimate concurrent in-flight requests at peak."""

    peak_requests_per_second = (forecast.requests_per_minute * forecast.peak_multiplier) / 60
    seconds = forecast.target_latency_ms / 1000
    return max(1, math.ceil(peak_requests_per_second * seconds))


def build_plan(forecast: WorkloadForecast, pool: CapacityPool, headroom_percent: int) -> CapacityPlan:
    """Sequence 03-05: compute tokens, concurrency, replicas, and gaps."""

    required_tpm = required_tokens_per_minute(forecast, headroom_percent)
    concurrency = required_concurrency(forecast)
    replicas_for_tokens = math.ceil(required_tpm / pool.tokens_per_replica_per_minute)
    replicas_for_concurrency = math.ceil(concurrency / pool.max_concurrency_per_replica)
    required_replicas = max(1, replicas_for_tokens, replicas_for_concurrency)
    provider_ok = required_tpm <= pool.provider_tokens_per_minute
    gateway_ok = required_replicas <= pool.gateway_replicas
    if not provider_ok:
        action = "request_provider_quota"
    elif not gateway_ok:
        action = f"scale_gateway_to_{required_replicas}_replicas"
    else:
        action = "capacity_ready"
    return CapacityPlan(
        required_tokens_per_minute=required_tpm,
        required_concurrency=concurrency,
        required_replicas=required_replicas,
        current_replicas=pool.gateway_replicas,
        provider_quota_ok=provider_ok,
        gateway_capacity_ok=gateway_ok,
        recommended_action=action,
    )
