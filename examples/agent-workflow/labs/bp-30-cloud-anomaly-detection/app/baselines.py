"""Baseline repository for infrastructure metrics."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Baseline


class BaselineRepository:
    """Return expected metric behavior by service and metric."""

    def __init__(self) -> None:
        self.baselines = {
            ("checkout", "error_rate"): Baseline("checkout", "error_rate", 1.0, 100.0),
            ("checkout", "latency_ms"): Baseline("checkout", "latency_ms", 250.0, 80.0),
            ("checkout", "cpu_percent"): Baseline("checkout", "cpu_percent", 55.0, 60.0),
            ("search", "error_rate"): Baseline("search", "error_rate", 1.5, 100.0),
        }

    def get(self, service: str, metric_name: str) -> Baseline | None:
        """Sequence 02: load baseline before scoring a metric."""

        return self.baselines.get((service, metric_name))
