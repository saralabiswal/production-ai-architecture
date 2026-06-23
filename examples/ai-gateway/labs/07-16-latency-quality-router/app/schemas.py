"""Typed contracts for the Latency Quality Router learning example.

Learning comment format:
- Sequence XX: maps code to `docs/diagrams/latency-quality-router/code-calling-sequence.md`.
- Purpose: explains why the class or method exists in the architecture.
- Gate N: marks an important deterministic control decision.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class TaskInput:
    """The user task the platform must serve under latency and quality constraints.

    Example:
    - type: "grounded_answer"
    - content: "What is the refund window?"
    - source_refs: ["kb://refund-policy"]
    """

    type: str
    content: str
    source_refs: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TaskInput":
        """Sequence 03: normalize raw task JSON into a typed task object."""

        return cls(
            type=data["type"],
            content=data.get("content", ""),
            source_refs=list(data.get("source_refs", [])),
        )


@dataclass(frozen=True)
class Constraints:
    """Caller constraints used by routing and latency budget decisions.

    Example:
    - latency_budget_ms: 3000
    - quality_tier: "standard"
    - allow_degraded: true
    - cache_mode: "read_write"
    """

    latency_budget_ms: int = 3000
    quality_tier: str = "standard"
    max_cost_usd: float = 0.05
    allow_degraded: bool = True
    cache_mode: str = "read_write"

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "Constraints":
        """Sequence 03: apply safe defaults when optional constraints are absent."""

        data = data or {}
        return cls(
            latency_budget_ms=int(data.get("latency_budget_ms", 3000)),
            quality_tier=data.get("quality_tier", "standard"),
            max_cost_usd=float(data.get("max_cost_usd", 0.05)),
            allow_degraded=bool(data.get("allow_degraded", True)),
            cache_mode=data.get("cache_mode", "read_write"),
        )


@dataclass(frozen=True)
class RiskContext:
    """Risk information that changes route depth and validation strictness."""

    tier: str = "low"
    data_classification: str = "internal"

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "RiskContext":
        """Sequence 03: normalize risk fields with learning-friendly defaults."""

        data = data or {}
        return cls(
            tier=data.get("tier", "low"),
            data_classification=data.get("data_classification", "internal"),
        )


@dataclass(frozen=True)
class LatencyQualityRequest:
    """Request contract for `POST /v1/ai-routing/decide`.

    Purpose: make the routing input explicit so the service can operate on
    typed fields instead of raw dictionaries.
    """

    tenant_id: str
    user_id: str
    request_id: str
    task: TaskInput
    constraints: Constraints = field(default_factory=Constraints)
    risk: RiskContext = field(default_factory=RiskContext)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LatencyQualityRequest":
        """Sequence 03: convert raw JSON into the typed request shape."""

        return cls(
            tenant_id=data["tenant_id"],
            user_id=data["user_id"],
            request_id=data["request_id"],
            task=TaskInput.from_dict(data["task"]),
            constraints=Constraints.from_dict(data.get("constraints")),
            risk=RiskContext.from_dict(data.get("risk")),
        )


@dataclass(frozen=True)
class Identity:
    """Trusted caller identity after header validation."""

    tenant_id: str
    app_id: str
    user_id: str
    scopes: set[str]


@dataclass
class TenantPolicy:
    """Tenant policy used by deterministic request checks."""

    tenant_id: str
    allowed_quality_tiers: set[str]
    allowed_data_classes: set[str]
    monthly_cost_budget_usd: float
    remaining_cost_usd: float


@dataclass(frozen=True)
class RouteProfile:
    """A latency-quality profile selected for one task.

    Example:
    - `interactive_fast`: no retrieval, small model, strict timeout
    - `grounded_quality`: retrieval, citations, grounding validation
    """

    profile_id: str
    task_types: set[str]
    risk_tiers: set[str]
    p95_target_ms: int
    min_sync_budget_ms: int
    model_route_id: str
    retrieval_top_k: int
    rerank_top_k: int
    validation_level: str
    fallback_mode: str


@dataclass(frozen=True)
class ModelRoute:
    """Provider/model route that can serve a selected profile."""

    route_id: str
    provider: str
    model: str
    timeout_ms: int
    quality_score: float
    cost_per_1k_tokens: float
    fallback_route_id: str | None = None
    health_score: float = 1.0
    enabled: bool = True


@dataclass(frozen=True)
class RouteDecision:
    """Decision returned by the profile resolver, budget allocator, and route planner."""

    profile_id: str
    model_route: str
    retrieval_top_k: int
    rerank_top_k: int
    validation_level: str
    reason_codes: list[str] = field(default_factory=list)
    async_required: bool = False


@dataclass(frozen=True)
class RetrievedContext:
    """One retrieved source chunk used by grounded answer routes."""

    doc_id: str
    chunk_id: str
    text: str
    source_uri: str
    score: int


@dataclass(frozen=True)
class PolicyDecision:
    """Allow, deny, or review decision with stable reason codes."""

    allowed: bool
    review_required: bool = False
    reason_codes: list[str] = field(default_factory=list)
    policy_version: str = "latency-quality-policy-2026-06"


@dataclass(frozen=True)
class LatencyBreakdown:
    """Latency budget and observed stage timings."""

    budget_ms: int
    actual_ms: int = 0
    cache_ms: int = 0
    retrieval_ms: int = 0
    model_ms: int = 0
    validation_ms: int = 0


@dataclass(frozen=True)
class QualityResult:
    """Quality controls applied before returning a response."""

    citations_required: bool
    grounding_checked: bool
    confidence: float
    reason_codes: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Observability:
    """Trace metadata and decision flow returned to readers and tests."""

    trace_id: str
    policy_version: str
    decision_flow: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ProviderResult:
    """Normalized provider output independent of any provider SDK."""

    text: str
    citations: list[str]
    confidence: float
    latency_ms: int
    input_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class LatencyQualityResponse:
    """Stable response contract returned by all terminal paths."""

    request_id: str
    status: str
    output: dict[str, Any]
    policy_decision: PolicyDecision
    route_decision: RouteDecision | None
    latency: LatencyBreakdown
    quality: QualityResult
    observability: Observability
    cached: bool = False
    degraded_reason: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert nested dataclasses into JSON-safe dictionaries."""

        return asdict(self)
