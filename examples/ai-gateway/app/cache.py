"""Tenant- and policy-scoped response cache for the AI Gateway example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

from .schemas import GatewayRequest, Identity, Route


@dataclass
class CachedValue:
    """Serialized response fragment stored in the in-memory cache."""

    output: dict[str, Any]
    usage: dict[str, Any]
    cost: dict[str, Any]
    route_id: str


class ResponseCache:
    """Small in-memory cache used to demonstrate cacheable gateway responses."""

    def __init__(self) -> None:
        """Create the cache store.

        Purpose: the example uses a dict so caching behavior is visible without
        adding Redis or another external dependency.
        """

        self._items: dict[str, CachedValue] = {}

    def key(
        self,
        request: GatewayRequest,
        identity: Identity,
        route: Route,
        policy_version: str,
    ) -> str:
        """Sequence 12b: build a stable key for cache lookup.

        Purpose: keep cached responses isolated by tenant, app, route, model,
        policy version, prompt content, and output limit.
        """

        # Build the exact control context that makes a cached response safe to
        # reuse.
        #
        # Example:
        #   tenant_id = "tnt_demo"
        #   app_id = "support-console"
        #   route_id = "standard"
        #   model = "mock-small"
        #   task/content = user's prompt
        #
        # If any of these values changes, the hash changes and the old cached
        # response is not reused.
        #
        # The policy version is part of the key so old responses are not reused
        # after governance rules change.
        raw = {
            "tenant_id": request.tenant_id,
            "app_id": identity.app_id,
            "route_id": route.route_id,
            "model": route.model,
            "policy_version": policy_version,
            "task": request.input.task,
            "content": request.input.content,
            "max_output_tokens": request.options.max_output_tokens,
        }
        # `sort_keys=True` makes the JSON stable. The same logical key always
        # produces the same string before hashing.
        encoded = json.dumps(raw, sort_keys=True).encode("utf-8")

        # Hashing keeps the in-memory key compact and avoids storing raw prompt
        # text as the dictionary key.
        return hashlib.sha256(encoded).hexdigest()

    def get(self, key: str) -> CachedValue | None:
        """Sequence 12b-13c: return a cached response if the key exists."""

        # Dictionary lookup:
        #   key present -> CachedValue
        #   key missing -> None
        return self._items.get(key)

    def set(self, key: str, value: CachedValue) -> None:
        """Sequence 23d: store a successful provider response for reuse."""

        self._items[key] = value
