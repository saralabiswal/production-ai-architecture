"""Typed request and response contracts for the AI Gateway example.

Purpose: these dataclasses are the stable boundary between the HTTP adapter,
gateway service, policy layer, provider adapter, and browser UI. The rest of
the code uses these objects instead of passing raw dictionaries around.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class GatewayInput:
    """User task payload sent to the gateway.

    Purpose: separate the user's intent (`task`) from supporting text
    (`content`) and execution hints (`constraints`).
    """

    task: str
    content: str = ""
    constraints: dict[str, Any] = field(default_factory=dict)


@dataclass
class GatewayOptions:
    """Execution controls selected by the caller or workbench UI.

    Purpose: options drive route selection, cache behavior, degraded fallback,
    and provider output limits without changing the input task itself.
    """

    quality_tier: str = "standard"
    requested_model: str | None = None
    allow_degraded: bool = True
    cache_mode: str = "read_write"
    max_output_tokens: int = 500


@dataclass
class GatewayRequest:
    """Normalized model request used by the gateway control path."""

    tenant_id: str
    user_id: str
    request_id: str
    input: GatewayInput
    options: GatewayOptions = field(default_factory=GatewayOptions)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "GatewayRequest":
        """Sequence 02-03: normalize raw JSON into typed dataclasses.

        Purpose: keep request-shape defaults in one place. Required identity
        fields intentionally use direct indexing so malformed requests fail
        early at the HTTP boundary.
        """

        # Nested objects are optional in the raw JSON, so the parser replaces
        # missing sections with empty dictionaries before applying defaults.
        raw_input = payload.get("input") or {}
        raw_options = payload.get("options") or {}
        return cls(
            tenant_id=payload["tenant_id"],
            user_id=payload["user_id"],
            request_id=payload["request_id"],
            input=GatewayInput(
                task=raw_input.get("task", ""),
                content=raw_input.get("content", ""),
                constraints=raw_input.get("constraints") or {},
            ),
            options=GatewayOptions(
                quality_tier=raw_options.get("quality_tier", "standard"),
                requested_model=raw_options.get("requested_model"),
                allow_degraded=raw_options.get("allow_degraded", True),
                cache_mode=raw_options.get("cache_mode", "read_write"),
                max_output_tokens=raw_options.get("max_output_tokens", 500),
            ),
        )


@dataclass(frozen=True)
class Identity:
    """Authenticated caller context after header validation.

    Purpose: carry tenant, app, user, and scopes into policy and cache-key code.
    """

    tenant_id: str
    app_id: str
    user_id: str
    scopes: frozenset[str]


@dataclass(frozen=True)
class Route:
    """Provider/model route selected by the gateway.

    Purpose: one route captures model identity, timeout, fallback, and cost data
    so routing, provider calls, budgeting, and responses agree on the same plan.
    """

    route_id: str
    provider: str
    model: str
    quality_tier: str
    timeout_ms: int
    fallback_route_id: str | None = None
    input_cost_per_1k: float = 0.0
    output_cost_per_1k: float = 0.0


@dataclass
class Usage:
    """Provider token usage returned to the caller and budget ledger."""

    input_tokens: int
    output_tokens: int

    @property
    def total_tokens(self) -> int:
        """Return the total tokens consumed by one provider call."""

        return self.input_tokens + self.output_tokens


@dataclass
class PolicyDecision:
    """Structured policy result from pre-request or post-response checks.

    Purpose: explain whether the gateway can proceed, whether human review is
    required, and which reason codes should be shown in response/audit output.
    """

    allowed: bool
    review_required: bool = False
    reason_codes: list[str] = field(default_factory=list)
    risk_tier: str = "low"


@dataclass
class ProviderResult:
    """Text, usage, and raw metadata returned by a model provider adapter."""

    text: str
    usage: Usage
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass
class GatewayResponse:
    """Stable response contract returned by every terminal gateway path."""

    request_id: str
    status: str
    output: dict[str, Any]
    policy_decision: PolicyDecision
    route: Route | None
    usage: Usage
    cost: dict[str, Any]
    observability: dict[str, Any]
    cached: bool = False
    degraded_reason: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Sequence 26: convert dataclasses into JSON-safe dictionaries."""

        data = asdict(self)

        # `asdict` handles nested dataclasses, but keeping this explicit makes
        # the nullable route field obvious to readers and tests.
        if self.route is None:
            data["route"] = None
        return data
