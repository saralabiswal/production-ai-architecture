"""Data residency policy."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Region, RegionRequest

STRICT_CLASSIFICATIONS = {"restricted", "regulated"}


def required_residency_group(request: RegionRequest) -> str:
    """Map the user region to a residency group."""

    if request.user_region.startswith("eu"):
        return "eu"
    return "us"


def eligible_regions(request: RegionRequest, regions: list[Region]) -> list[Region]:
    """Sequence 02: filter regions by data residency rules.

    Restricted data must stay in the user's residency group. General data can
    fail over cross-region only when the request explicitly allows it.
    """

    required = required_residency_group(request)
    if request.data_classification in STRICT_CLASSIFICATIONS or not request.allow_cross_region_failover:
        return [region for region in regions if region.residency_group == required]
    return regions
