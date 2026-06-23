"""Prompt normalization helpers for cache keys and semantic-style lookup."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import hashlib
import re

STOPWORDS = {
    "a",
    "an",
    "and",
    "can",
    "for",
    "in",
    "is",
    "me",
    "of",
    "please",
    "the",
    "to",
    "what",
    "you",
}


def canonical_prompt(task: str, content: str) -> str:
    """Return a stable prompt representation for exact cache keys.

    Exact cache keys should not change because of repeated spaces or case. The
    lab does not reorder words because exact caching must still preserve prompt
    meaning.
    """

    merged = f"{task.strip()}\n{content.strip()}".lower()
    return re.sub(r"\s+", " ", merged).strip()


def prompt_fingerprint(task: str, content: str) -> str:
    """Hash the canonical prompt so cache keys stay short and opaque."""

    return hashlib.sha256(canonical_prompt(task, content).encode("utf-8")).hexdigest()[:16]


def semantic_terms(task: str, content: str) -> set[str]:
    """Extract teaching-friendly terms for semantic-style cache lookup.

    Production semantic caches typically use embeddings and distance thresholds.
    This lab uses important-token overlap so the behavior is deterministic and
    readable in tests.
    """

    tokens = re.findall(r"[a-z0-9]+", canonical_prompt(task, content))
    return {token for token in tokens if token not in STOPWORDS and len(token) > 2}


def cache_key(tenant_id: str, app_id: str, model: str, policy_version: str, fingerprint: str) -> str:
    """Build the exact-match cache key.

    Tenant, app, model, and policy version are part of the key to prevent one
    control context from reusing another context's answer.
    """

    return f"{tenant_id}:{app_id}:{model}:{policy_version}:{fingerprint}"
