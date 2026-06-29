# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

LAB_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB_ROOT))

from app.providers.aws_cloudwatch import AwsCloudWatchMetricReader, CloudWatchMetricQuery
from app.providers.oci_monitoring import OciMonitoringMetricReader, OciMonitoringMetricQuery


class FakeCloudWatchClient:
    def __init__(self) -> None:
        self.request = None

    def get_metric_data(self, **kwargs):
        self.request = kwargs
        return {"MetricDataResults": [{"Id": "m0", "Values": [10.0, 99.0]}]}


class FakeOciMonitoringModels:
    class SummarizeMetricsDataDetails(SimpleNamespace):
        pass


class FakeOciMonitoringClient:
    def __init__(self) -> None:
        self.calls = []

    def summarize_metrics_data(self, compartment_id, details):
        self.calls.append((compartment_id, details))
        return SimpleNamespace(
            data=[SimpleNamespace(aggregated_datapoints=[SimpleNamespace(value=42.0)])]
        )


class CloudMetricProviderTests(unittest.TestCase):
    def test_aws_cloudwatch_builds_get_metric_data_request(self):
        client = FakeCloudWatchClient()
        reader = AwsCloudWatchMetricReader(client=client)
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        end = datetime(2026, 1, 1, 0, 5, tzinfo=timezone.utc)

        points = reader.read_latest(
            [
                CloudWatchMetricQuery(
                    service="checkout",
                    namespace="AWS/ApplicationELB",
                    metric_name="TargetResponseTime",
                    dimensions={"LoadBalancer": "app/demo"},
                )
            ],
            start,
            end,
        )

        metric = client.request["MetricDataQueries"][0]["MetricStat"]["Metric"]
        self.assertEqual(metric["Namespace"], "AWS/ApplicationELB")
        self.assertEqual(metric["MetricName"], "TargetResponseTime")
        self.assertEqual(points[0].service, "checkout")
        self.assertEqual(points[0].value, 99.0)

    def test_oci_monitoring_builds_summarize_metrics_request(self):
        client = FakeOciMonitoringClient()
        reader = OciMonitoringMetricReader(
            client=client,
            models=FakeOciMonitoringModels,
            compartment_id="ocid1.compartment.oc1..demo",
        )
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        end = datetime(2026, 1, 1, 0, 5, tzinfo=timezone.utc)

        points = reader.read_latest(
            [
                OciMonitoringMetricQuery(
                    service="checkout",
                    namespace="oci_computeagent",
                    metric_name="CpuUtilization",
                    query="CpuUtilization[1m].mean()",
                )
            ],
            start,
            end,
        )

        compartment_id, details = client.calls[0]
        self.assertEqual(compartment_id, "ocid1.compartment.oc1..demo")
        self.assertEqual(details.namespace, "oci_computeagent")
        self.assertEqual(details.query, "CpuUtilization[1m].mean()")
        self.assertEqual(points[0].metric_name, "CpuUtilization")
        self.assertEqual(points[0].value, 42.0)


if __name__ == "__main__":
    unittest.main()
