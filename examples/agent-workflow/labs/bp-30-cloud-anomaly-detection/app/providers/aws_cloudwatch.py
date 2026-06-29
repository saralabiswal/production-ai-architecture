"""Optional AWS CloudWatch metric reader for cloud anomaly detection.

Official API reference:
- Boto3 CloudWatch `get_metric_data`:
  https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/cloudwatch/client/get_metric_data.html
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from ..schemas import MetricPoint


@dataclass(frozen=True)
class CloudWatchMetricQuery:
    """One CloudWatch metric query mapped into the lab's `MetricPoint`."""

    service: str
    namespace: str
    metric_name: str
    dimensions: dict[str, str]
    stat: str = "Average"


class AwsCloudWatchMetricReader:
    """Read CloudWatch metrics and normalize latest values into MetricPoint."""

    def __init__(self, client=None, region_name: str = "us-east-1") -> None:
        self.client = client
        self.region_name = region_name

    def read_latest(
        self,
        queries: list[CloudWatchMetricQuery],
        start_time: datetime,
        end_time: datetime,
        period_seconds: int = 60,
    ) -> list[MetricPoint]:
        """Call CloudWatch `get_metric_data()` and return latest values."""

        client = self.client or self._create_client()
        request = self._build_request(queries, start_time, end_time, period_seconds)

        # Actual AWS API call. The response contains one result per query ID,
        # each with timestamp/value arrays. We use the latest value per metric.
        response = client.get_metric_data(**request)
        return self._to_metric_points(queries, response)

    def _build_request(
        self,
        queries: list[CloudWatchMetricQuery],
        start_time: datetime,
        end_time: datetime,
        period_seconds: int,
    ) -> dict:
        """Build CloudWatch MetricDataQueries."""

        metric_data_queries = []
        for index, query in enumerate(queries):
            metric_data_queries.append(
                {
                    "Id": f"m{index}",
                    "MetricStat": {
                        "Metric": {
                            "Namespace": query.namespace,
                            "MetricName": query.metric_name,
                            "Dimensions": [
                                {"Name": name, "Value": value} for name, value in query.dimensions.items()
                            ],
                        },
                        "Period": period_seconds,
                        "Stat": query.stat,
                    },
                    "ReturnData": True,
                }
            )
        return {"MetricDataQueries": metric_data_queries, "StartTime": start_time, "EndTime": end_time}

    def _to_metric_points(self, queries: list[CloudWatchMetricQuery], response: dict) -> list[MetricPoint]:
        """Convert CloudWatch results into lab metric points."""

        query_by_id = {f"m{index}": query for index, query in enumerate(queries)}
        points: list[MetricPoint] = []
        for result in response.get("MetricDataResults", []):
            values = result.get("Values", [])
            if not values:
                continue
            query = query_by_id[result["Id"]]
            points.append(MetricPoint(query.service, query.metric_name, float(values[-1])))
        return points

    def _create_client(self):
        """Create a real Boto3 CloudWatch client only when needed."""

        try:
            import boto3
        except ImportError as exc:
            raise RuntimeError("boto3 is required to use AwsCloudWatchMetricReader") from exc
        return boto3.client("cloudwatch", region_name=self.region_name)
