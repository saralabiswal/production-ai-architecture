"""Metric anomaly scoring."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .baselines import BaselineRepository
from .schemas import AnomalyFinding, MetricPoint


class AnomalyDetector:
    """Compare metric points with baseline tolerance."""

    def __init__(self, baselines: BaselineRepository) -> None:
        self.baselines = baselines

    def detect(self, metrics: list[MetricPoint]) -> list[AnomalyFinding]:
        """Sequence 03: return findings for metrics outside expected range."""

        findings: list[AnomalyFinding] = []
        for metric in metrics:
            baseline = self.baselines.get(metric.service, metric.metric_name)
            if baseline is None:
                continue
            allowed = baseline.expected * (1 + baseline.tolerance_percent / 100)
            if metric.value <= allowed:
                continue
            ratio = metric.value / max(baseline.expected, 0.1)
            severity = "critical" if ratio >= 4 else "warning"
            findings.append(
                AnomalyFinding(
                    service=metric.service,
                    metric_name=metric.metric_name,
                    value=metric.value,
                    expected=baseline.expected,
                    severity=severity,
                    reason_code=f"{metric.metric_name}_above_baseline",
                )
            )
        return findings
