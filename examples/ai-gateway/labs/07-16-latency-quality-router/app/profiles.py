"""Task-profile selection for latency-quality routing.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/latency-quality-router/code-calling-sequence.md`.
- Gate N: marks an explicit routing control decision.
- Purpose: explains why profile selection is separate from model selection.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .config import RouterConfig
from .schemas import LatencyQualityRequest, RouteProfile


class ProfileSelectionError(Exception):
    """Raised when no deterministic profile can serve the request.

    Purpose: profile selection should fail closed. If the system cannot map a
    task to an approved profile, it should not guess a model route.
    """

    def __init__(self, reason_code: str) -> None:
        super().__init__(reason_code)
        self.reason_code = reason_code


class TaskProfileResolver:
    """Maps request task/risk/quality fields to a route profile.

    Purpose: separate "what kind of work is this?" from "which model serves it?"
    so the router can reason about latency, retrieval depth, validation depth,
    fallback mode, and review behavior before provider selection.
    """

    def __init__(self, config: RouterConfig) -> None:
        """Store route-profile configuration for deterministic lookup."""

        self.config = config

    def select_profile(self, request: LatencyQualityRequest) -> RouteProfile:
        """Sequence 09-10 / Gate 2: select a latency-quality profile.

        Example:
        - `classification` -> `interactive_fast`
        - `grounded_answer` -> `grounded_quality`
        - high-risk/regulated requests -> `regulated`
        """

        # Highest-risk requests win over caller preference. A caller cannot ask
        # for `quality_tier=fast` and bypass the regulated profile when the
        # request is high risk or explicitly marked as a regulated decision.
        if request.risk.tier == "high" or request.task.type == "regulated_decision":
            return self.config.profiles["regulated"]

        # Explicit fast mode chooses the lowest-latency profile. This branch is
        # useful for classification/autocomplete style work where low latency is
        # more important than retrieval or deep validation.
        if request.constraints.quality_tier == "fast":
            return self.config.profiles["interactive_fast"]

        # Normal routing first looks for a profile that declares support for
        # both the task type and risk tier. This keeps task semantics in config
        # instead of scattering task-name checks throughout the service.
        for profile in self.config.profiles.values():
            if request.task.type in profile.task_types and request.risk.tier in profile.risk_tiers:
                return profile

        # If no task-specific profile matches, quality tier provides a controlled
        # fallback. Premium gets deeper reasoning; standard gets the general
        # profile. This is still deterministic and config-backed.
        if request.constraints.quality_tier == "premium":
            return self.config.profiles["deep_reasoning"]
        if request.constraints.quality_tier == "standard":
            return self.config.profiles["standard"]

        # Unknown quality tiers or task combinations fail closed so the router
        # does not silently choose an unapproved execution path.
        raise ProfileSelectionError("profile_not_found")
