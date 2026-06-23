"""Gateway instance worker simulation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import AvailabilityRequest, GatewayInstance


class InstanceFailure(RuntimeError):
    """Raised when one gateway instance fails mid-request."""


class GatewayWorker:
    """Execute the request on a selected gateway instance."""

    def handle(self, request: AvailabilityRequest, instance: GatewayInstance) -> str:
        """Sequence 05: return output or fail so the service can retry elsewhere."""

        if any(marker in request.prompt for marker in instance.fail_markers):
            raise InstanceFailure(f"{instance.instance_id} failed while handling request")
        return f"[{instance.instance_id}/{instance.zone}] {request.prompt.strip()[:120]}"
