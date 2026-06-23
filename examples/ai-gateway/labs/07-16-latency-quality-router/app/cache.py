"""Tenant-scoped response cache for latency-sensitive routes."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

from .schemas import Identity, LatencyQualityRequest, ModelRoute, RouteDecision


@dataclass(frozen=True)
class CachedResponse:
    """Stored response payload plus quality and route metadata."""

    output: dict[str, Any]
    confidence: float
    citations: list[str]


class ResponseCache:
    """In-memory cache that demonstrates safe cache-key boundaries."""

    def __init__(self) -> None:
        self._store: dict[str, CachedResponse] = {}

    def key(
        self,
        request: LatencyQualityRequest,
        identity: Identity,
        route: ModelRoute,
        decision: RouteDecision,
        policy_version: str,
    ) -> str:
        """Sequence 15 / Gate 5: build a tenant/app/route/policy scoped key."""

        material = {
            "tenant_id": identity.tenant_id,
            "app_id": identity.app_id,
            "profile_id": decision.profile_id,
            "model_route": route.route_id,
            "model": route.model,
            "policy_version": policy_version,
            "task_type": request.task.type,
            "content": request.task.content,
            "source_refs": request.task.source_refs,
            "validation_level": decision.validation_level,
        }
        encoded = json.dumps(material, sort_keys=True).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()

    def get(self, key: str) -> CachedResponse | None:
        """Return cached response for an exact control-context match."""

        return self._store.get(key)

    def set(self, key: str, value: CachedResponse) -> None:
        """Store completed response output."""

        self._store[key] = value
