"""Small telemetry helpers for the Latency Quality Router example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import time
from uuid import uuid4


def new_trace_id() -> str:
    """Return a short trace ID that links response and audit records."""

    return f"trace_{uuid4().hex[:12]}"


def now_ms() -> int:
    """Current epoch time in milliseconds."""

    return int(time.time() * 1000)
