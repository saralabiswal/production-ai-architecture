"""Regional provider simulation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import RegionRequest


class RegionalProvider:
    """Return deterministic output from the selected region."""

    def __init__(self) -> None:
        self.call_count_by_region: dict[str, int] = {}

    def generate(self, request: RegionRequest, region_id: str) -> str:
        """Sequence 06: invoke the selected regional serving stack."""

        self.call_count_by_region[region_id] = self.call_count_by_region.get(region_id, 0) + 1
        return f"[{region_id}] {request.prompt.strip()[:120]}"
