"""Optional OCI Monitoring metric reader for cloud anomaly detection.

Official API reference:
- `MonitoringClient.summarize_metrics_data`:
  https://docs.oracle.com/en-us/iaas/tools/python/latest/api/monitoring/client/oci.monitoring.MonitoringClient.html#oci.monitoring.MonitoringClient.summarize_metrics_data
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from ..schemas import MetricPoint


@dataclass(frozen=True)
class OciMonitoringMetricQuery:
    """One OCI Monitoring query mapped into the lab's `MetricPoint`."""

    service: str
    namespace: str
    metric_name: str
    query: str


class OciMonitoringMetricReader:
    """Read OCI Monitoring metrics and normalize latest aggregated datapoints."""

    def __init__(self, client=None, models=None, compartment_id: str = "") -> None:
        self.client = client
        self.models = models
        self.compartment_id = compartment_id

    def read_latest(
        self,
        queries: list[OciMonitoringMetricQuery],
        start_time: datetime,
        end_time: datetime,
    ) -> list[MetricPoint]:
        """Call OCI `summarize_metrics_data()` for each query."""

        if not self.compartment_id:
            raise RuntimeError("compartment_id is required")

        client = self.client or self._create_client()
        points: list[MetricPoint] = []
        for query in queries:
            details = self._build_details(query, start_time, end_time)

            # Actual OCI API call. OCI Monitoring uses Monitoring Query Language
            # strings in SummarizeMetricsDataDetails.
            response = client.summarize_metrics_data(self.compartment_id, details)
            points.extend(self._to_metric_points(query, getattr(response, "data", response)))
        return points

    def _build_details(self, query: OciMonitoringMetricQuery, start_time: datetime, end_time: datetime):
        """Build an OCI SummarizeMetricsDataDetails model."""

        models = self.models or self._load_models()
        return models.SummarizeMetricsDataDetails(
            namespace=query.namespace,
            query=query.query,
            start_time=start_time,
            end_time=end_time,
        )

    def _to_metric_points(self, query: OciMonitoringMetricQuery, results) -> list[MetricPoint]:
        """Convert OCI aggregated datapoints into lab metric points."""

        points: list[MetricPoint] = []
        for item in results or []:
            datapoints = getattr(item, "aggregated_datapoints", []) or []
            if not datapoints:
                continue
            points.append(MetricPoint(query.service, query.metric_name, float(getattr(datapoints[-1], "value"))))
        return points

    def _create_client(self):
        """Create a real OCI Monitoring client only when needed."""

        try:
            import oci
        except ImportError as exc:
            raise RuntimeError("oci is required to use OciMonitoringMetricReader") from exc
        return oci.monitoring.MonitoringClient(oci.config.from_file())

    def _load_models(self):
        """Load OCI Monitoring SDK model classes."""

        try:
            import oci
        except ImportError as exc:
            raise RuntimeError("oci is required to build OCI Monitoring models") from exc
        return oci.monitoring.models
