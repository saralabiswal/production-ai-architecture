"""Optional cloud telemetry adapters for the anomaly detection lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from .aws_cloudwatch import AwsCloudWatchMetricReader, CloudWatchMetricQuery
from .oci_monitoring import OciMonitoringMetricReader, OciMonitoringMetricQuery

__all__ = [
    "AwsCloudWatchMetricReader",
    "CloudWatchMetricQuery",
    "OciMonitoringMetricReader",
    "OciMonitoringMetricQuery",
]
