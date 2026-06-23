"""Deterministic multi-modal scoring for the lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re
from dataclasses import dataclass

from .schemas import SearchAsset, SearchHit

TOKEN_RE = re.compile(r"[a-z0-9]+")


def tokenize(value: str) -> set[str]:
    """Convert text to lowercase tokens for deterministic overlap scoring."""

    return set(TOKEN_RE.findall(value.lower()))


@dataclass(frozen=True)
class ScoreEvidence:
    """Intermediate score plus the fields that matched the query."""

    score: float
    matched_fields: list[str]
    reason_codes: list[str]
    snippet: str


def score_asset(asset: SearchAsset, query_tokens: set[str]) -> ScoreEvidence:
    """Sequence 06: score one asset across all available modality signals.

    Purpose: production systems usually compare embeddings from text, images,
    audio, video frames, optical character recognition, and metadata. This lab
    uses token overlap with different field weights so engineers can see the
    fusion behavior without requiring a vector database or model dependency.
    """

    # Field weights model the intuition that a title or visual label match is
    # usually stronger than a long body-text match. The values are simple on
    # purpose; the lesson is the fusion boundary, not the specific formula.
    fields = [
        ("title", asset.title, 2.0, "title_match"),
        ("text", asset.text, 1.4, "text_match"),
        ("visual_labels", " ".join(asset.visual_labels), 2.2, "visual_match"),
        ("ocr_text", asset.ocr_text, 1.8, "ocr_match"),
        ("transcript", asset.transcript, 1.8, "transcript_match"),
    ]

    score = 0.0
    matched_fields: list[str] = []
    reason_codes: list[str] = []
    snippets: list[str] = []

    for field_name, value, weight, reason_code in fields:
        field_tokens = tokenize(value)
        overlap = query_tokens & field_tokens
        if not overlap:
            continue

        score += len(overlap) * weight
        matched_fields.append(field_name)
        reason_codes.append(reason_code)
        if value:
            snippets.append(value.strip())

    snippet = snippets[0][:180] if snippets else ""
    return ScoreEvidence(
        score=round(score, 3),
        matched_fields=matched_fields,
        reason_codes=reason_codes,
        snippet=snippet,
    )


def hit_from_asset(asset: SearchAsset, evidence: ScoreEvidence) -> SearchHit:
    """Sequence 09: convert a scored asset into a stable response hit."""

    return SearchHit(
        asset_id=asset.asset_id,
        title=asset.title,
        modality=asset.modality,
        source_uri=asset.source_uri,
        updated_at=asset.updated_at,
        score=evidence.score,
        matched_fields=evidence.matched_fields,
        reason_codes=evidence.reason_codes,
        snippet=evidence.snippet,
    )
