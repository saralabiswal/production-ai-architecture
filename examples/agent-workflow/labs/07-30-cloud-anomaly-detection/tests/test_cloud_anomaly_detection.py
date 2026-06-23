# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.schemas import AnomalyRequest, MetricPoint
from app.service import CloudAnomalyDetectionService


def request(*, key: str, metrics: list[MetricPoint] | None = None, tenant: str = "tenant_demo"):
    return AnomalyRequest(
        request_id=f"req_{key}",
        tenant_id=tenant,
        region="us-east",
        metrics=metrics if metrics is not None else [MetricPoint("checkout", "error_rate", 1.2)],
        idempotency_key=key,
    )


class CloudAnomalyDetectionTests(unittest.TestCase):
    def test_normal_metrics_return_normal(self):
        service = CloudAnomalyDetectionService()

        result = service.analyze(request(key="k1"))

        self.assertEqual(result.status, "normal")
        self.assertEqual(result.findings, [])

    def test_single_warning_anomaly_is_detected_without_incident(self):
        service = CloudAnomalyDetectionService()

        result = service.analyze(request(key="k1", metrics=[MetricPoint("checkout", "latency_ms", 500)]))

        self.assertEqual(result.status, "anomaly_detected")
        self.assertEqual(result.findings[0].severity, "warning")
        self.assertIsNone(result.incident)

    def test_correlated_findings_create_incident(self):
        service = CloudAnomalyDetectionService()

        result = service.analyze(
            request(
                key="k1",
                metrics=[
                    MetricPoint("checkout", "latency_ms", 600),
                    MetricPoint("checkout", "cpu_percent", 95),
                ],
            )
        )

        self.assertEqual(result.status, "incident_created")
        self.assertEqual(result.incident.service, "checkout")

    def test_critical_finding_creates_incident(self):
        service = CloudAnomalyDetectionService()

        result = service.analyze(request(key="k1", metrics=[MetricPoint("checkout", "error_rate", 5.0)]))

        self.assertEqual(result.status, "incident_created")
        self.assertEqual(result.incident.severity, "critical")

    def test_unknown_metric_is_ignored(self):
        service = CloudAnomalyDetectionService()

        result = service.analyze(request(key="k1", metrics=[MetricPoint("checkout", "unknown_metric", 999)]))

        self.assertEqual(result.status, "normal")

    def test_empty_batch_is_denied(self):
        service = CloudAnomalyDetectionService()

        result = service.analyze(request(key="k1", metrics=[]))

        self.assertEqual(result.status, "policy_denied")
        self.assertEqual(result.reason_codes, ["empty_metric_batch"])

    def test_idempotency_replays_without_duplicate_audit(self):
        service = CloudAnomalyDetectionService()

        first = service.analyze(request(key="same", metrics=[MetricPoint("checkout", "error_rate", 5.0)]))
        second = service.analyze(request(key="same", metrics=[MetricPoint("checkout", "error_rate", 5.0)]))

        self.assertTrue(second.replayed)
        self.assertEqual(second.incident, first.incident)
        self.assertEqual(len(service.audit.events), 1)


if __name__ == "__main__":
    unittest.main()
