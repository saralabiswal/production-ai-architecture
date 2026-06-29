"""Cache eligibility policy."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import CacheRequest

VALID_CACHE_MODES = {"read_write", "semantic_read_write", "write_only", "no_cache"}
SENSITIVE_TERMS = {"password", "ssn", "credit card", "secret token"}


def evaluate_request(request: CacheRequest) -> list[str]:
    """Sequence 02 / Gate 1: validate whether the request can use caching."""

    errors: list[str] = []
    if request.cache_mode not in VALID_CACHE_MODES:
        errors.append("invalid_cache_mode")
    if request.freshness_seconds < 0:
        errors.append("invalid_freshness")
    if not request.tenant_id or not request.app_id or not request.model:
        errors.append("missing_cache_context")
    return errors


def should_bypass_cache(request: CacheRequest) -> list[str]:
    """Sequence 03 / Gate 2: decide whether reads/writes must be bypassed.

    `no_cache` is an explicit product decision. Sensitive prompts are a safety
    decision: the model can still answer, but the result should not be reused.
    """

    text = f"{request.task} {request.content}".lower()
    if request.cache_mode == "no_cache":
        return ["cache_disabled_by_request"]
    if any(term in text for term in SENSITIVE_TERMS):
        return ["sensitive_prompt_cache_bypass"]
    return []
