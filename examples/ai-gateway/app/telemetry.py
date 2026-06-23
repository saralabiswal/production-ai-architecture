"""Tiny telemetry helpers for trace IDs and latency measurement."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import time
import uuid


def new_trace_id() -> str:
    """Create a trace ID shared by response, decision flow, and audit."""

    return "trace_" + uuid.uuid4().hex[:16]


def now_ms() -> int:
    """Return wall-clock time in milliseconds for audit latency fields."""

    return int(time.time() * 1000)
