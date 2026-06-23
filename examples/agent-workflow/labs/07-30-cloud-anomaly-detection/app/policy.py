"""Request policy for anomaly detection."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AnomalyRequest


def evaluate_request(request: AnomalyRequest) -> list[str]:
    """Sequence 01a: validate tenant, region, and metric payload."""

    if not request.tenant_id:
        return ["missing_tenant"]
    if not request.region:
        return ["missing_region"]
    if not request.metrics:
        return ["empty_metric_batch"]
    return []
